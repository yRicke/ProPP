from urllib.parse import urlencode

from axes.handlers.proxy import AxesProxyHandler
from django import forms
from django.conf import settings
from django.contrib.sessions.backends.db import SessionStore
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods

from .cakto import CaktoIndisponivel, consultar_pedido, tem_compra_aprovada


COOKIE = 'conferencia_pedidos'
SESSAO_DURACAO = 365 * 24 * 60 * 60
STATUS_PEDIDO = {
    'paid': 'Pago',
    'waiting_payment': 'Aguardando pagamento',
    'authorized': 'Autorizado',
    'processing': 'Em processamento',
    'in_settlement': 'Em efetivação',
    'partially_paid': 'Parcialmente pago',
    'refused': 'Recusado',
    'blocked': 'Bloqueado',
    'canceled': 'Cancelado',
    'refunded': 'Reembolsado',
    'refund_requested': 'Reembolso solicitado',
    'chargedback': 'Compra contestada',
    'prechargeback': 'Contestação em análise',
    'in_protest': 'Em protesto',
    'acquirer_error': 'Erro no pagamento',
    'retrying': 'Em nova tentativa',
    'scheduled': 'Agendado',
    'MED': 'Em análise de devolução',
}


class AcessoPedidosForm(forms.Form):
    password = forms.CharField(
        label='Senha', strip=False, max_length=1024,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password', 'required': True}),
    )


class ConsultaPedidoForm(forms.Form):
    pedido = forms.RegexField(
        label='Número do pedido', regex=r'\A#?[a-zA-Z0-9-]+\Z', max_length=64,
        error_messages={'invalid': 'Digite o número do pedido que aparece no e-mail da Cakto.'},
        widget=forms.TextInput(attrs={'autocomplete': 'off', 'autocapitalize': 'none', 'spellcheck': 'false'}),
    )

    def clean_pedido(self):
        return self.cleaned_data['pedido'].removeprefix('#')


class EmailCompraForm(forms.Form):
    email_compra = forms.EmailField(
        label='E-mail usado na compra', max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'autocapitalize': 'none', 'spellcheck': 'false'}),
    )


@never_cache
@sensitive_post_parameters('email_compra')
@sensitive_variables('form', 'email')
@require_http_methods(['GET', 'HEAD', 'POST'])
def iniciar_mentoria(request):
    template = 'accounts/iniciar_mentoria.html'
    form = EmailCompraForm(request.POST if request.method == 'POST' else None)
    contexto = {'form': form}
    if form.is_bound and form.is_valid():
        credenciais = {'username': '[consulta-email-compra]'}
        if not AxesProxyHandler.is_allowed(request, credenciais):
            form.add_error(None, 'Muitas tentativas. Aguarde alguns minutos para tentar novamente.')
            return render(request, template, contexto, status=429)
        email = form.cleaned_data['email_compra']
        try:
            numero = settings.MENTORIA_WHATSAPP
            if not numero:
                raise CaktoIndisponivel
            if tem_compra_aprovada(email):
                texto = 'Oi, acabei de comprar a mentoria e gostaria de saber mais.'
                return redirect(f'https://wa.me/{numero}?{urlencode({"text": texto})}')
        except CaktoIndisponivel:
            contexto['indisponivel'] = True
            return render(request, template, contexto, status=503)
        AxesProxyHandler.user_login_failed(sender=__name__, credentials=credenciais, request=request)
        form.add_error('email_compra', 'Não encontramos uma compra aprovada para este e-mail. Confira o endereço usado na Cakto.')
    return render(request, template, contexto)


@never_cache
@sensitive_post_parameters('password', 'pedido')
@sensitive_variables('senha', 'marca', 'sessao', 'pedido', 'form')
@require_http_methods(['GET', 'HEAD', 'POST'])
def confirmar_pedido(request):
    template = 'accounts/confirmar_pedido.html'
    senha = settings.CONFIRMAR_PEDIDO_SENHA
    if not senha:
        return render(request, template, {'desativado': True}, status=503)

    sessao = SessionStore(session_key=request.COOKIES.get(COOKIE))
    marca = salted_hmac('confirmar-pedido.sessao', senha, algorithm='sha256').hexdigest()
    autorizado = constant_time_compare(sessao.get('acesso', ''), marca)
    post = request.method == 'POST'
    acao = request.POST.get('acao') if post else None
    caminho = reverse('confirmar-pedido')

    if post and acao == 'sair':
        sessao.flush()
        resposta = redirect('confirmar-pedido')
        resposta.delete_cookie(COOKIE, path=caminho, samesite='Strict')
        return resposta

    if not autorizado:
        form = AcessoPedidosForm(request.POST if acao == 'entrar' else None)
        if form.is_bound:
            credenciais = {'username': '[conferencia-pedidos]'}
            if not AxesProxyHandler.is_allowed(request, credenciais):
                form.add_error(None, 'Muitas tentativas. Aguarde alguns minutos para tentar novamente.')
                return render(request, template, {'form': form}, status=429)
            if form.is_valid():
                if constant_time_compare(form.cleaned_data['password'], senha):
                    sessao.cycle_key()
                    sessao['acesso'] = marca
                    sessao.set_expiry(SESSAO_DURACAO)
                    sessao.save()
                    resposta = redirect('confirmar-pedido')
                    resposta.set_cookie(
                        COOKIE, sessao.session_key, max_age=SESSAO_DURACAO, path=caminho,
                        httponly=True, secure=settings.SESSION_COOKIE_SECURE, samesite='Strict',
                    )
                    return resposta
                AxesProxyHandler.user_login_failed(sender=__name__, credentials=credenciais, request=request)
                form.add_error('password', 'Senha incorreta.')
        return render(request, template, {'form': form}, status=401 if form.is_bound else 200)

    form = ConsultaPedidoForm(request.POST if acao == 'consultar' else None)
    contexto = {'autorizado': True, 'form': form}
    if form.is_bound and form.is_valid():
        try:
            pedido = consultar_pedido(form.cleaned_data['pedido'])
        except CaktoIndisponivel:
            contexto['indisponivel'] = True
            return render(request, template, contexto, status=503)
        if pedido:
            status = pedido['status']
            pedido['status_texto'] = STATUS_PEDIDO.get(status, 'Status não reconhecido')
            pedido['pago'] = status == 'paid'
        contexto.update(consultado=True, pedido=pedido)
    return render(request, template, contexto)
