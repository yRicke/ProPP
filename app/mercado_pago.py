import hmac
import json
import re
from contextlib import closing
from decimal import Decimal, InvalidOperation
from http.client import HTTPSConnection, HTTPException
from urllib.parse import urlsplit

from django.conf import settings
from django.urls import reverse
from django.views.decorators.debug import sensitive_variables


class ErroMercadoPago(Exception):
    def __init__(self, mensagem, *, status_http=None):
        super().__init__(mensagem)
        self.status_http = status_http


def checkout_configurado():
    if not settings.MERCADO_PAGO_ACCESS_TOKEN or not settings.MENTORIA_VALOR:
        return False
    return settings.MERCADO_PAGO_AMBIENTE == 'teste' or bool(
        settings.MERCADO_PAGO_WEBHOOK_SECRET and settings.MERCADO_PAGO_URL_PUBLICA
    )


@sensitive_variables('headers')
def requisitar(metodo, caminho, *, payload=None, idempotencia=None):
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {settings.MERCADO_PAGO_ACCESS_TOKEN}',
    }
    if idempotencia:
        headers['X-Idempotency-Key'] = idempotencia
        headers['Content-Type'] = 'application/json'
    body = json.dumps(payload).encode() if payload is not None else None
    try:
        with closing(HTTPSConnection('api.mercadopago.com', timeout=8)) as conexao:
            conexao.request(metodo, caminho, body=body, headers=headers)
            resposta = conexao.getresponse()
            if not 200 <= resposta.status < 300:
                raise ErroMercadoPago(
                    f'Mercado Pago respondeu HTTP {resposta.status}.', status_http=resposta.status,
                )
            dados = json.loads(resposta.read())
    except (OSError, HTTPException, ValueError) as exc:
        raise ErroMercadoPago('Não foi possível ler a resposta do Mercado Pago.') from exc
    if not isinstance(dados, dict):
        raise ErroMercadoPago('Resposta inesperada do Mercado Pago.')
    return dados


def ordem_do_ambiente(ordem_id, ambiente):
    if not isinstance(ordem_id, str) or not re.fullmatch(r'ORD[A-Z0-9]{1,61}', ordem_id):
        return False
    return ordem_id.startswith('ORDTST') == (ambiente == 'teste')


def criar_ordem(pedido):
    valor = format(pedido.valor, '.2f')
    payload = {
        'type': 'online',
        'processing_mode': 'manual',
        'total_amount': valor,
        'external_reference': str(pedido.pk),
        'payer': {'email': pedido.email_comprador},
        'items': [{'title': 'Mentoria com Jériton', 'quantity': 1, 'unit_price': valor}],
    }
    if pedido.url_publica:
        url = pedido.url_publica + reverse('checkout-retorno', args=[pedido.pk])
        payload['config'] = {'online': {
            'success_url': url,
            'failure_url': url,
            'pending_url': url,
            'auto_return': 'all',
        }}
    return requisitar('POST', '/v1/orders', payload=payload, idempotencia=str(pedido.pk))


def consultar_ordem(ordem_id):
    if not ordem_do_ambiente(ordem_id, settings.MERCADO_PAGO_AMBIENTE):
        raise ErroMercadoPago('A ordem não pertence ao ambiente configurado.')
    return requisitar('GET', f'/v1/orders/{ordem_id}')


def validar_checkout_url(url):
    if not isinstance(url, str) or len(url) > 1000 or re.search(r'[\x00-\x20\x7f]', url):
        raise ErroMercadoPago('O Mercado Pago devolveu um endereço de checkout inválido.')
    try:
        destino = urlsplit(url)
        valido = (
            destino.scheme == 'https'
            and destino.netloc in ('www.mercadopago.com.br', 'mercadopago.com.br')
            and destino.path.startswith('/checkout/')
        )
    except ValueError:
        valido = False
    if not valido:
        raise ErroMercadoPago('O Mercado Pago devolveu um endereço de checkout inválido.')
    return url


def valor_confere(valor_remoto, valor_esperado):
    try:
        return Decimal(str(valor_remoto)) == valor_esperado
    except InvalidOperation:
        return False


def assinatura_valida(ordem_id, request_id, assinatura):
    secret = settings.MERCADO_PAGO_WEBHOOK_SECRET
    if not secret or not request_id or not assinatura:
        return False
    partes = dict(
        (chave.strip(), valor.strip())
        for chave, _, valor in (campo.partition('=') for campo in assinatura.split(','))
    )
    ts = partes.get('ts', '')
    v1 = partes.get('v1', '')
    if not re.fullmatch(r'[0-9]{10,13}', ts) or not re.fullmatch(r'[0-9a-f]{64}', v1):
        return False
    manifesto = f'id:{ordem_id};request-id:{request_id};ts:{ts};'
    esperado = hmac.digest(secret.encode(), manifesto.encode(), 'sha256').hex()
    return hmac.compare_digest(esperado, v1)
