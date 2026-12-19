from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from .mercado_pago import ErroMercadoPago, ordem_do_ambiente, valor_confere
from .models import PedidoMentoria, Perfil, generate_matricula


def contato_whatsapp(user):
    number = settings.MENTORIA_WHATSAPP
    if not number or not user.is_authenticated:
        return None
    perfil = getattr(user, 'perfil', None)
    if not perfil or not perfil.mentoria_paga:
        return None

    name = user.get_full_name() or user.username
    message = (
        f'Olá! Sou {name}, matrícula {perfil.matricula}. '
        'Meu pagamento da mentoria com Jériton foi confirmado. '
        'Gostaria de saber quais são os próximos passos.'
    )
    return {'numero': f'+{number}', 'url': f'https://wa.me/{number}?{urlencode({"text": message})}'}


@transaction.atomic
def preparar_pedido(user, email):
    perfil = Perfil.for_user(user)
    perfil = Perfil.objects.select_for_update().get(pk=perfil.pk)
    if perfil.mentoria_paga:
        return None

    pedido, _ = PedidoMentoria.objects.get_or_create(
        user=user,
        ambiente=settings.MERCADO_PAGO_AMBIENTE,
        estado=PedidoMentoria.Estado.ABERTO,
        defaults={
            'valor': settings.MENTORIA_VALOR,
            'email_comprador': email,
            'url_publica': settings.MERCADO_PAGO_URL_PUBLICA,
        },
    )
    return pedido


def _validar_ordem(pedido, ordem_id, dados):
    referencia = dados.get('external_reference')
    if (
        not ordem_do_ambiente(ordem_id, pedido.ambiente)
        or dados.get('id') != ordem_id
        or (pedido.ordem_id and pedido.ordem_id != ordem_id)
        or (referencia != str(pedido.pk) and (referencia is not None or not pedido.ordem_id))
    ):
        raise ErroMercadoPago('A ordem do Mercado Pago não corresponde ao pedido.')

    moeda = dados.get('currency') or dados.get('currency_id')
    if moeda != 'BRL' and (moeda is not None or not pedido.ordem_id):
        raise ErroMercadoPago('Moeda da ordem inválida.')
    total = dados.get('total_amount')
    if not valor_confere(total, pedido.valor) and (total is not None or not pedido.ordem_id):
        raise ErroMercadoPago('O valor da ordem difere do pedido.')


def _somar_pagamentos_creditados(dados):
    try:
        return sum(
            Decimal(str(pagamento['paid_amount']))
            for pagamento in dados['transactions']['payments']
            if pagamento['status'] == 'processed' and pagamento['status_detail'] == 'accredited'
        )
    except (KeyError, TypeError, InvalidOperation):
        return None


def _gerar_matricula(perfil, pedido):
    perfil.pagamento_confirmado = pedido
    for _ in range(5):
        perfil.matricula = generate_matricula()
        try:
            with transaction.atomic():
                perfil.save(update_fields=('matricula', 'pagamento_confirmado'))
            return
        except IntegrityError:
            if not Perfil.objects.filter(matricula=perfil.matricula).exclude(pk=perfil.pk).exists():
                raise
    raise IntegrityError('Não foi possível gerar uma matrícula única.')


@transaction.atomic
def sincronizar_pedido(pedido, ordem_id, dados, *, checkout_url=''):
    perfil = Perfil.objects.select_for_update().get(user_id=pedido.user_id)
    pedido = PedidoMentoria.objects.select_for_update().get(pk=pedido.pk)
    _validar_ordem(pedido, ordem_id, dados)
    pedido.ordem_id = ordem_id
    if checkout_url:
        pedido.checkout_url = checkout_url

    status = dados.get('status')
    detalhe = dados.get('status_detail')
    if status in ('refunded', 'charged_back'):
        pedido.estado = PedidoMentoria.Estado.ESTORNADO
        if perfil.pagamento_confirmado_id == pedido.pk:
            perfil.matricula = None
            perfil.pagamento_confirmado = None
            perfil.save(update_fields=('matricula', 'pagamento_confirmado'))
    elif status == 'processed' and detalhe in ('accredited', None) and (
        pedido.estado != PedidoMentoria.Estado.ESTORNADO
    ):
        valor_pago = dados.get('total_paid_amount') if detalhe == 'accredited' else None
        if valor_pago is None:
            valor_pago = _somar_pagamentos_creditados(dados)
        if not valor_confere(valor_pago, pedido.valor):
            raise ErroMercadoPago('O total pago difere do pedido.')
        if not perfil.mentoria_paga:
            _gerar_matricula(perfil, pedido)
        pedido.estado = PedidoMentoria.Estado.PAGO
        pedido.confirmado_em = pedido.confirmado_em or timezone.now()
    elif status in ('failed', 'canceled', 'expired') and pedido.estado == PedidoMentoria.Estado.ABERTO:
        pedido.estado = PedidoMentoria.Estado.ENCERRADO

    pedido.save(update_fields=('ordem_id', 'checkout_url', 'estado', 'confirmado_em'))
    return pedido
