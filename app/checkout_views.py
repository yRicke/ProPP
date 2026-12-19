import logging
from uuid import UUID

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from . import mercado_pago
from .mentoria import preparar_pedido, sincronizar_pedido
from .models import PedidoMentoria


logger = logging.getLogger(__name__)


def pedidos_do_ambiente():
    return PedidoMentoria.objects.filter(ambiente=settings.MERCADO_PAGO_AMBIENTE)


def consultar_pedido(pedido):
    try:
        dados = mercado_pago.consultar_ordem(pedido.ordem_id)
    except mercado_pago.ErroMercadoPago as exc:
        if exc.status_http != 404 or pedido.ambiente != 'teste':
            raise
        pedidos_do_ambiente().filter(
            pk=pedido.pk, ordem_id=pedido.ordem_id, estado=PedidoMentoria.Estado.ABERTO,
        ).update(estado=PedidoMentoria.Estado.ENCERRADO)
        pedido.refresh_from_db()
        return pedido, None
    return sincronizar_pedido(pedido, pedido.ordem_id, dados), dados


@never_cache
@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def checkout(request):
    perfil = getattr(request.user, 'perfil', None)
    if perfil and perfil.mentoria_paga:
        return render(request, 'accounts/checkout.html', {'pago': True})

    pedido_aberto = pedidos_do_ambiente().filter(
        user=request.user, estado=PedidoMentoria.Estado.ABERTO,
    ).only('referencia', 'ordem_id', 'valor').first()
    pedido_consultavel = pedido_aberto if pedido_aberto and pedido_aberto.ordem_id else None

    if settings.CAKTO_CHECKOUT_URL:
        if request.method == 'POST':
            return redirect(settings.CAKTO_CHECKOUT_URL)
        return render(request, 'accounts/checkout.html', {
            'cakto_checkout_url': settings.CAKTO_CHECKOUT_URL,
            'pedido_aberto': pedido_consultavel,
        })

    configurado = mercado_pago.checkout_configurado()
    email = request.user.email
    if settings.MERCADO_PAGO_AMBIENTE == 'teste':
        email = settings.MERCADO_PAGO_EMAIL_COMPRADOR_TESTE or email

    contexto = {
        'configurado': configurado,
        'valor': pedido_aberto.valor if pedido_aberto else settings.MENTORIA_VALOR,
        'tem_email': bool(email),
        'ambiente_teste': settings.MERCADO_PAGO_AMBIENTE == 'teste',
        'pedido_aberto': pedido_consultavel,
    }
    if request.method != 'POST' or not configurado or not email:
        return render(
            request, 'accounts/checkout.html', contexto,
            status=503 if request.method == 'POST' else 200,
        )

    for _ in range(2):
        pedido = preparar_pedido(request.user, email)
        if pedido is None:
            break
        try:
            if pedido.ordem_id and pedido.checkout_url:
                pedido, dados = consultar_pedido(pedido)
                if dados is None and pedido.estado == PedidoMentoria.Estado.ENCERRADO:
                    continue
            else:
                dados = mercado_pago.criar_ordem(pedido)
                checkout_url = mercado_pago.validar_checkout_url(dados.get('checkout_url'))
                pedido = sincronizar_pedido(pedido, dados.get('id'), dados, checkout_url=checkout_url)
            if dados and pedido.estado == PedidoMentoria.Estado.ABERTO and dados.get('status') == 'created':
                return redirect(mercado_pago.validar_checkout_url(pedido.checkout_url))
        except mercado_pago.ErroMercadoPago as exc:
            logger.warning('Checkout Mercado Pago %s: %s', pedido.pk, exc)
            return render(request, 'accounts/checkout.html', {**contexto, 'erro': True}, status=502)

        return redirect('checkout-retorno', referencia=pedido.pk)
    return redirect('checkout')


@never_cache
@login_required
@require_safe
def checkout_retorno(request, referencia):
    pedido = get_object_or_404(pedidos_do_ambiente(), pk=referencia, user=request.user)
    erro = False
    if pedido.ordem_id and pedido.estado == PedidoMentoria.Estado.ABERTO:
        try:
            pedido, _ = consultar_pedido(pedido)
        except mercado_pago.ErroMercadoPago as exc:
            logger.warning('Retorno Mercado Pago %s: %s', pedido.pk, exc)
            erro = True
    return render(
        request, 'accounts/checkout_retorno.html',
        {'pedido': pedido, 'erro': erro}, status=502 if erro else 200,
    )


@csrf_exempt
@require_POST
def mercado_pago_webhook(request):
    ordem_assinada = request.GET.get('data.id', '')
    ordem_id = ordem_assinada.upper()
    if not mercado_pago.ordem_do_ambiente(ordem_id, settings.MERCADO_PAGO_AMBIENTE):
        return HttpResponse(status=400)
    if not mercado_pago.assinatura_valida(
        ordem_assinada, request.headers.get('x-request-id'), request.headers.get('x-signature'),
    ):
        return HttpResponse(status=401)
    if not settings.MERCADO_PAGO_ACCESS_TOKEN:
        return HttpResponse(status=503)
    try:
        dados = mercado_pago.consultar_ordem(ordem_id)
        pedido = pedidos_do_ambiente().filter(ordem_id=ordem_id).first()
        if pedido is None:
            try:
                referencia = UUID(dados.get('external_reference', ''))
            except (ValueError, TypeError, AttributeError):
                return HttpResponse(status=200)
            pedido = pedidos_do_ambiente().filter(pk=referencia).first()
        if pedido:
            sincronizar_pedido(pedido, ordem_id, dados)
    except mercado_pago.ErroMercadoPago as exc:
        logger.warning('Notificação Mercado Pago %s: %s', ordem_id, exc)
        return HttpResponse(status=502)
    return HttpResponse(status=200)
