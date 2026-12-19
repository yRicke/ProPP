import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.cache import cache
from django.utils.crypto import salted_hmac
from django.views.decorators.debug import sensitive_variables


API_URL = 'https://api.cakto.com.br/public_api/'


class CaktoIndisponivel(Exception):
    pass


@sensitive_variables()
def _json(request):
    try:
        with urlopen(request, timeout=5) as response:
            return json.load(response)
    except (URLError, OSError, ValueError):
        raise CaktoIndisponivel from None


@sensitive_variables()
def _token():
    client_id = settings.CAKTO_CLIENT_ID
    secret = settings.CAKTO_CLIENT_SECRET
    if not client_id or not secret:
        raise CaktoIndisponivel

    chave = 'cakto-token:' + salted_hmac('cakto.api', f'{client_id}:{secret}').hexdigest()
    token = cache.get(chave)
    if token:
        return token

    body = urlencode({'client_id': client_id, 'client_secret': secret}).encode()
    data = _json(Request(API_URL + 'token/', data=body, headers={
        'Content-Type': 'application/x-www-form-urlencoded',
    }))
    if not isinstance(data, dict) or not isinstance(data.get('access_token'), str) or not data['access_token']:
        raise CaktoIndisponivel
    token = data['access_token']
    expires = data.get('expires_in')
    if isinstance(expires, int) and expires > 60:
        cache.set(chave, token, timeout=expires - 60)
    return token


@sensitive_variables()
def _pedidos(token, moeda, **filtros):
    produto_id = settings.CAKTO_MENTORIA_PRODUTO_ID
    if not produto_id:
        raise CaktoIndisponivel

    params = urlencode({'product': produto_id, 'currency': moeda, **filtros})
    request = Request(API_URL + 'orders/?' + params, headers={'Accept': 'application/json'})
    request.add_unredirected_header('Authorization', f'Bearer {token}')
    data = _json(request)
    if not isinstance(data, dict) or not isinstance(data.get('results'), list):
        raise CaktoIndisponivel
    pedidos = [
        pedido for pedido in data['results']
        if (pedido.get('product') or {}).get('id') == produto_id
    ]
    return pedidos, bool(data.get('next'))


def _texto_contato(valor):
    if not isinstance(valor, str):
        return None
    texto = valor.strip()
    return texto or None


@sensitive_variables()
def _buscar_pedido(referencia):
    token = _token()
    for moeda in ('BRL', 'USD'):
        pedidos, _ = _pedidos(token, moeda, refId=referencia)
        for pedido in pedidos:
            if pedido.get('refId') == referencia:
                return pedido
    return None


@sensitive_variables()
def consultar_pedido(referencia):
    pedido = _buscar_pedido(referencia)
    if not pedido:
        return None
    return {
        'referencia': pedido['refId'],
        'status': pedido.get('status'),
    }


@sensitive_variables()
def consultar_pedido_com_contato(referencia):
    pedido = _buscar_pedido(referencia)
    if not pedido:
        return None
    cliente = pedido.get('customer')
    if not isinstance(cliente, dict):
        cliente = {}
    return {
        'referencia': pedido['refId'],
        'status': pedido.get('status'),
        'nome': _texto_contato(cliente.get('name')),
        'telefone': _texto_contato(cliente.get('phone')),
        'email': _texto_contato(cliente.get('email')),
    }


@sensitive_variables()
def tem_compra_aprovada(email):
    token = _token()
    email = email.casefold()
    email_oculto = False
    for moeda in ('BRL', 'USD'):
        for pagina in range(1, 6):
            pedidos, tem_proxima = _pedidos(token, moeda, customer=email, status='paid', page=pagina, limit=100)
            for pedido in pedidos:
                if pedido.get('status') != 'paid':
                    continue
                email_compra = (pedido.get('customer') or {}).get('email')
                if not email_compra:
                    email_oculto = True
                elif email_compra.casefold() == email:
                    return True
            if not tem_proxima:
                break
        else:
            raise CaktoIndisponivel
    if email_oculto:
        raise CaktoIndisponivel
    return False
