from urllib.parse import urlencode

from django import forms
from django.conf import settings
from django.shortcuts import redirect, render
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods

from .cakto import (
    CaktoIndisponivel,
    consultar_pedido,
    consultar_pedido_com_contato,
    tem_compra_aprovada,
)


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


class SenhaAdminForm(forms.Form):
    senha = forms.CharField(
        label='Senha de acesso', max_length=256,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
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
        form.add_error('email_compra', 'Não encontramos uma compra aprovada para este e-mail. Confira o endereço usado na Cakto.')
    return render(request, template, contexto)


@never_cache
@sensitive_post_parameters('pedido')
@sensitive_variables('pedido', 'form', 'referencia')
@require_http_methods(['GET', 'HEAD', 'POST'])
def confirmar_pedido(request):
    template = 'accounts/confirmar_pedido.html'
    form = ConsultaPedidoForm(request.POST if request.method == 'POST' else None)
    contexto = {'form': form}
    if form.is_bound and form.is_valid():
        referencia = form.cleaned_data['pedido']
        try:
            pedido = consultar_pedido(referencia)
        except CaktoIndisponivel:
            contexto['indisponivel'] = True
            return render(request, template, contexto, status=503)
        if pedido:
            status = pedido['status']
            contexto['pedido'] = {
                'referencia': referencia,
                'status_texto': STATUS_PEDIDO.get(status, 'Status não reconhecido'),
                'pago': status == 'paid',
            }
        contexto['consultado'] = True
    return render(request, template, contexto)


@never_cache
@sensitive_post_parameters('pedido', 'senha')
@sensitive_variables('pedido', 'form', 'referencia', 'senha_configurada', 'senha_informada')
@require_http_methods(['GET', 'HEAD', 'POST'])
def consultar_pedido_admin(request):
    template = 'accounts/admin_pedidos.html'
    senha_configurada = settings.PEDIDOS_ADMIN_SENHA
    if not senha_configurada:
        return render(request, template, {'desativado': True}, status=503)

    if request.method == 'POST' and request.POST.get('acao') == 'sair':
        request.session.pop('pedidos_admin_autorizado', None)
        return redirect('admin-pedidos')

    autorizado = bool(request.session.get('pedidos_admin_autorizado'))
    if not autorizado:
        form = SenhaAdminForm(request.POST if request.method == 'POST' else None)
        if form.is_bound and form.is_valid():
            senha_informada = form.cleaned_data['senha']
            if constant_time_compare(senha_informada, senha_configurada):
                request.session['pedidos_admin_autorizado'] = True
                return redirect('admin-pedidos')
            form.add_error('senha', 'Senha incorreta.')
        return render(request, template, {'form': form, 'autorizado': False})

    form = ConsultaPedidoForm(request.POST if request.method == 'POST' else None)
    contexto = {'form': form, 'autorizado': True}
    if form.is_bound and form.is_valid():
        referencia = form.cleaned_data['pedido']
        try:
            pedido = consultar_pedido_com_contato(referencia)
        except CaktoIndisponivel:
            contexto['indisponivel'] = True
            return render(request, template, contexto, status=503)
        if pedido:
            status = pedido['status']
            nome = pedido['nome']
            telefone = pedido['telefone']
            email = pedido['email']
            contexto['pedido'] = {
                'referencia': pedido['referencia'],
                'status_texto': STATUS_PEDIDO.get(status, 'Status não reconhecido'),
                'pago': status == 'paid',
                'nome': nome,
                'telefone': telefone,
                'email': email,
                'contato_indisponivel': not any((nome, telefone, email)),
            }
        contexto['consultado'] = True
    return render(request, template, contexto)
