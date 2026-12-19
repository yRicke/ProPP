import hmac
import json
from decimal import Decimal
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .mercado_pago import ErroMercadoPago
from .models import PedidoMentoria, Perfil


BACKEND = 'django.contrib.auth.backends.ModelBackend'
ORDEM_TESTE = 'ORDTST01TESTEPRO'
CHECKOUT_URL = 'https://www.mercadopago.com.br/checkout/v1/redirect?order_id=' + ORDEM_TESTE
SECRET = 'segredo-webhook-exclusivo-dos-testes'


@override_settings(
    SECURE_SSL_REDIRECT=False,
    CAKTO_CHECKOUT_URL='',
    MENTORIA_VALOR=Decimal('10.00'),
    MENTORIA_WHATSAPP='5564992915026',
    MERCADO_PAGO_ACCESS_TOKEN='token-exclusivo-dos-testes',
    MERCADO_PAGO_WEBHOOK_SECRET=SECRET,
    MERCADO_PAGO_AMBIENTE='teste',
    MERCADO_PAGO_EMAIL_COMPRADOR_TESTE='comprador-teste@example.com',
    MERCADO_PAGO_URL_PUBLICA='https://pro.example.com',
)
class MercadoPagoTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='joao', first_name='João Alencar', email='joao@example.com',
        )
        self.perfil = Perfil.for_user(self.user, '(64) 99999-0000')
        self.client.force_login(self.user, backend=BACKEND)
        self.checkout = reverse('checkout')
        self.webhook = reverse('mercado-pago-webhook')

    @override_settings(CAKTO_CHECKOUT_URL='https://pay.cakto.com.br/344c637_1504434')
    def test_checkout_cakto_redireciona_sem_criar_pedido_no_mercado_pago(self):
        url = 'https://pay.cakto.com.br/344c637_1504434'
        with patch('app.checkout_views.mercado_pago.criar_ordem') as criar_ordem:
            self.assertRedirects(self.client.get(self.checkout), url, fetch_redirect_response=False)
            self.assertRedirects(self.client.post(self.checkout), url, fetch_redirect_response=False)
            criar_ordem.assert_not_called()
        self.assertFalse(PedidoMentoria.objects.filter(user=self.user).exists())
        self.perfil.refresh_from_db()
        self.assertFalse(self.perfil.mentoria_paga)

    def dados_ordem(self, pedido, **overrides):
        return {
            'id': ORDEM_TESTE,
            'currency': 'BRL',
            'external_reference': str(pedido.pk),
            'total_amount': '10.00',
            'status': 'created',
            'checkout_url': CHECKOUT_URL,
            **overrides,
        }

    def confirmar(self, pedido, **overrides):
        return self.dados_ordem(pedido, **{
            'status': 'processed', 'status_detail': 'accredited', 'total_paid_amount': '10.00',
            **overrides,
        })

    def iniciar(self, client=None):
        def resposta_mercado_pago(method, path, *, payload, idempotencia):
            pedido = PedidoMentoria.objects.get(pk=payload['external_reference'])
            self.assertEqual((method, path, idempotencia), ('POST', '/v1/orders', str(pedido.pk)))
            self.assertEqual(payload['payer'], {'email': 'comprador-teste@example.com'})
            self.assertEqual(payload['total_amount'], '10.00')
            self.assertEqual(payload['items'][0]['unit_price'], '10.00')
            self.assertEqual(payload['config']['online']['success_url'],
                             'https://pro.example.com' + self.retorno(pedido))
            return self.dados_ordem(pedido)

        with patch('app.mercado_pago.requisitar', side_effect=resposta_mercado_pago):
            chosen_client = client or self.client
            token = chosen_client.cookies.get('csrftoken')
            data = {'csrfmiddlewaretoken': token.value} if token else {}
            self.assertRedirects(chosen_client.post(self.checkout, data), CHECKOUT_URL,
                                 fetch_redirect_response=False)
        return PedidoMentoria.objects.get(user=self.user)

    def retorno(self, pedido):
        return reverse('checkout-retorno', args=[pedido.pk])

    def notificar(self, ordem_id=ORDEM_TESTE, *, invalida=False):
        ts, request_id = '1796000000000', 'webhook-teste'
        manifesto = f'id:{ordem_id};request-id:{request_id};ts:{ts};'
        v1 = hmac.digest(SECRET.encode(), manifesto.encode(), 'sha256').hex()
        return Client(enforce_csrf_checks=True).post(
            f'{self.webhook}?data.id={ordem_id}&type=order', data='{}',
            content_type='application/json', HTTP_X_REQUEST_ID=request_id,
            HTTP_X_SIGNATURE=f'ts={ts},v1={"0" * 64 if invalida else v1}',
        )

    def test_checkout_requires_csrf_and_creates_order_without_unlocking_account(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user, backend=BACKEND)
        with patch('app.mercado_pago.requisitar') as requisitar:
            self.assertContains(client.get(self.checkout), 'Pagar com Mercado Pago')
            self.assertEqual(client.post(self.checkout).status_code, 403)
            requisitar.assert_not_called()
        self.iniciar(client)
        self.perfil.refresh_from_db()
        self.assertIsNone(self.perfil.matricula)
        self.assertNotContains(client.get(reverse('landing')), 'https://wa.me/')

    @override_settings(MERCADO_PAGO_ACCESS_TOKEN='')
    def test_checkout_fails_closed_without_configuration(self):
        self.assertContains(self.client.post(self.checkout), 'temporariamente indisponível', status_code=503)
        self.assertFalse(PedidoMentoria.objects.exists())

    def test_return_checks_order_with_mercado_pago_and_only_exposes_owned_order(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.consultar_ordem', return_value=self.dados_ordem(pedido)):
            pending = self.client.get(self.retorno(pedido) + '?status=approved&order_id=ignore')
        self.assertContains(pending, 'aguardando a confirmação')
        self.assertNotContains(pending, 'https://wa.me/')
        other = User.objects.create_user(username='outro')
        self.client.force_login(other, backend=BACKEND)
        self.assertEqual(self.client.get(self.retorno(pedido)).status_code, 404)

        self.client.force_login(self.user, backend=BACKEND)
        with patch('app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido)):
            result = self.client.get(self.retorno(pedido))
        self.assertContains(result, 'Pagamento confirmado')
        self.perfil.refresh_from_db()
        self.assertTrue(self.perfil.mentoria_paga)
        self.assertRegex(self.perfil.matricula, r'^[A-Z0-9]{5}$')
        destino = urlsplit(result.context['mentoria_whatsapp']['url'])
        self.assertEqual((destino.netloc, destino.path), ('wa.me', '/5564992915026'))
        self.assertIn(f'João Alencar, matrícula {self.perfil.matricula}', parse_qs(destino.query)['text'][0])
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, '+5564992915026')
        self.assertNotContains(landing, 'profile-data__code')
        self.assertNotContains(landing, 'href="/checkout/"')
        with patch('app.mercado_pago.requisitar') as requisitar:
            self.assertContains(self.client.post(self.checkout), 'Pagamento confirmado')
            requisitar.assert_not_called()

    def test_webhook_checks_signature_and_confirms_idempotently(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido)) as obter:
            self.assertEqual(self.notificar(invalida=True).status_code, 401)
            self.assertEqual(self.notificar(ordem_id='ORDPRODUCAO1').status_code, 400)
            obter.assert_not_called()
            self.assertEqual(self.notificar().status_code, 200)
            self.perfil.refresh_from_db()
            matricula = self.perfil.matricula
            self.assertEqual(self.notificar().status_code, 200)
        self.perfil.refresh_from_db()
        self.assertEqual(self.perfil.matricula, matricula)
        self.assertEqual(self.perfil.pagamento_confirmado_id, pedido.pk)

    def test_webhook_rejects_amount_currency_and_reference_mismatches(self):
        pedido = self.iniciar()
        for dados in (
            {'total_paid_amount': '0.01'}, {'currency': 'USD'}, {'external_reference': str(uuid4())},
        ):
            with self.subTest(dados=dados), patch(
                'app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido, **dados),
            ):
                self.assertEqual(self.notificar().status_code, 502)
                self.perfil.refresh_from_db()
                self.assertIsNone(self.perfil.matricula)

    def test_webhook_can_bind_an_order_before_create_response_is_saved(self):
        with patch('app.mercado_pago.requisitar', side_effect=ErroMercadoPago('tempo limite')):
            self.assertEqual(self.client.post(self.checkout).status_code, 502)
        pedido = PedidoMentoria.objects.get()
        self.assertIsNone(pedido.ordem_id)
        with patch('app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido)):
            self.assertEqual(self.notificar().status_code, 200)
        pedido.refresh_from_db()
        self.perfil.refresh_from_db()
        self.assertEqual(pedido.ordem_id, ORDEM_TESTE)
        self.assertTrue(self.perfil.mentoria_paga)

    def test_failed_order_leaves_account_unpaid_and_allows_new_attempt(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.consultar_ordem', return_value=self.dados_ordem(pedido, status='failed')):
            self.assertContains(self.client.get(self.retorno(pedido)), 'encerrado sem confirmação')
        self.perfil.refresh_from_db()
        self.assertIsNone(self.perfil.matricula)
        with patch('app.mercado_pago.requisitar', side_effect=ErroMercadoPago('tempo limite')) as enviar:
            self.assertEqual(self.client.post(self.checkout).status_code, 502)
        novo_pedido = PedidoMentoria.objects.get(estado=PedidoMentoria.Estado.ABERTO)
        self.assertNotEqual(novo_pedido.pk, pedido.pk)
        self.assertEqual(enviar.call_args.kwargs['idempotencia'], str(novo_pedido.pk))

    def test_checkout_replaces_test_order_missing_from_mercado_pago(self):
        pedido = self.iniciar()
        nova_ordem = 'ORDTST01NOVAORDEMPRO'
        nova_url = CHECKOUT_URL.replace(ORDEM_TESTE, nova_ordem)

        with patch('app.mercado_pago.HTTPSConnection') as conectar:
            conexao = conectar.return_value

            def responder():
                metodo, caminho = conexao.request.call_args.args
                if (metodo, caminho) == ('GET', f'/v1/orders/{ORDEM_TESTE}'):
                    return Mock(status=404)
                self.assertEqual((metodo, caminho), ('POST', '/v1/orders'))
                requisicao = conexao.request.call_args.kwargs
                referencia = json.loads(requisicao['body'])['external_reference']
                novo = PedidoMentoria.objects.get(pk=referencia, user=self.user)
                self.assertNotEqual(novo.pk, pedido.pk)
                self.assertEqual(requisicao['headers']['X-Idempotency-Key'], str(novo.pk))
                body = json.dumps(
                    self.dados_ordem(novo, id=nova_ordem, checkout_url=nova_url),
                ).encode()
                return Mock(status=201, **{'read.return_value': body})

            conexao.getresponse.side_effect = responder
            self.assertRedirects(self.client.post(self.checkout), nova_url, fetch_redirect_response=False)

        pedido.refresh_from_db()
        self.perfil.refresh_from_db()
        self.assertEqual(pedido.estado, PedidoMentoria.Estado.ENCERRADO)
        self.assertEqual(pedido.ordem_id, ORDEM_TESTE)
        self.assertEqual(PedidoMentoria.objects.get(estado=PedidoMentoria.Estado.ABERTO).ordem_id, nova_ordem)
        self.assertFalse(self.perfil.mentoria_paga)

    def test_return_closes_test_order_missing_from_mercado_pago(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.HTTPSConnection') as conectar:
            conectar.return_value.getresponse.return_value.status = 404
            self.assertContains(self.client.get(self.retorno(pedido)), 'encerrado sem confirmação')
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, PedidoMentoria.Estado.ENCERRADO)
        self.assertEqual(PedidoMentoria.objects.count(), 1)

    @override_settings(MERCADO_PAGO_AMBIENTE='producao')
    def test_checkout_preserves_live_order_missing_from_mercado_pago(self):
        pedido = PedidoMentoria.objects.create(
            user=self.user, ambiente='producao', valor='10.00', ordem_id='ORD01PRODUCAO',
            checkout_url=CHECKOUT_URL.replace(ORDEM_TESTE, 'ORD01PRODUCAO'),
        )
        with patch('app.mercado_pago.HTTPSConnection') as conectar:
            conectar.return_value.getresponse.return_value.status = 404
            self.assertEqual(self.client.post(self.checkout).status_code, 502)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, PedidoMentoria.Estado.ABERTO)
        self.assertEqual(PedidoMentoria.objects.count(), 1)

    def test_refund_clears_enrollment_and_stale_approval_does_not_restore_it(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.consultar_ordem') as obter:
            obter.return_value = self.confirmar(pedido)
            self.assertEqual(self.notificar().status_code, 200)
            obter.return_value = self.dados_ordem(pedido, status='refunded')
            self.assertEqual(self.notificar().status_code, 200)
            obter.return_value = self.confirmar(pedido)
            self.assertEqual(self.notificar().status_code, 200)
        self.perfil.refresh_from_db()
        self.assertIsNone(self.perfil.matricula)
        self.assertIsNone(self.perfil.pagamento_confirmado_id)
        self.assertNotContains(self.client.get(reverse('landing')), 'https://wa.me/')

    def test_retries_reuse_reference_and_never_follow_an_untrusted_checkout_url(self):
        with patch('app.mercado_pago.requisitar', side_effect=ErroMercadoPago('tempo limite')):
            self.assertEqual(self.client.post(self.checkout).status_code, 502)
        pedido = PedidoMentoria.objects.get()
        with patch('app.mercado_pago.requisitar', return_value=self.dados_ordem(
            pedido, checkout_url='https://www.mercadopago.com.br@outro.example/checkout/',
        )) as enviar:
            self.assertEqual(self.client.post(self.checkout).status_code, 502)
            self.assertEqual(enviar.call_args.kwargs['idempotencia'], str(pedido.pk))
        self.assertEqual(self.iniciar().pk, pedido.pk)

    def test_admin_verifies_only_accredited_enrollments(self):
        pedido = self.iniciar()
        with patch('app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido)):
            self.assertEqual(self.notificar().status_code, 200)
        self.perfil.refresh_from_db()
        matricula = self.perfil.matricula
        staff = User.objects.create_user(username='admin', is_staff=True)
        self.client.force_login(staff, backend=BACKEND)
        result = self.client.post(reverse('verificar-matricula'), {'matricula': matricula.lower()})
        self.assertContains(result, '<p class="status-pago">Pagamento confirmado</p>', html=True)
        self.assertContains(result, self.user.email)
        self.assertIn('no-store', result.headers['Cache-Control'])
        with override_settings(MERCADO_PAGO_AMBIENTE='producao'):
            result = self.client.post(reverse('verificar-matricula'), {'matricula': matricula})
            self.assertContains(result, 'Matrícula não encontrada.')

    def test_enrollment_requires_linked_payment_and_retries_code_collision(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Perfil.objects.filter(pk=self.perfil.pk).update(matricula='AC456')
        pedido = self.iniciar()
        other = User.objects.create_user(username='outro')
        outro_pedido = PedidoMentoria.objects.create(
            user=other, valor='10.00', ambiente='teste', estado=PedidoMentoria.Estado.PAGO,
        )
        Perfil.objects.create(user=other, matricula='AC456', pagamento_confirmado=outro_pedido)
        with (
            patch('app.mercado_pago.consultar_ordem', return_value=self.confirmar(pedido)),
            patch('app.mentoria.generate_matricula', side_effect=['AC456', 'BD789']),
        ):
            self.assertEqual(self.notificar().status_code, 200)
        self.perfil.refresh_from_db()
        self.assertEqual(self.perfil.matricula, 'BD789')
