from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from axes.models import AccessAttempt
from django.contrib.sessions.backends.db import SessionStore
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from . import cakto
from .pedidos_views import COOKIE, SESSAO_DURACAO


@override_settings(CONFIRMAR_PEDIDO_SENHA='senha-exclusiva-de-teste', SECURE_SSL_REDIRECT=False)
class ConferenciaPedidoTests(TestCase):
    def setUp(self):
        self.url = reverse('confirmar-pedido')

    @patch('app.pedidos_views.consultar_pedido')
    def test_consulta_exige_sessao_persistente_e_logout_a_revoga(self, consultar):
        consultar.return_value = {
            'referencia': 'CxA42', 'status': 'refunded', 'nome': 'Cliente Exemplo',
            'email': 'cliente@example.com', 'telefone': '61999990000',
        }
        dados = {'acao': 'consultar', 'pedido': '#CxA42'}
        self.assertNotContains(self.client.post(self.url, dados), 'Cliente Exemplo')
        consultar.assert_not_called()

        resposta = self.client.post(self.url, {'acao': 'entrar', 'password': 'senha-exclusiva-de-teste'})
        self.assertRedirects(resposta, self.url)
        cookie = resposta.cookies[COOKIE]
        self.assertEqual(cookie['max-age'], SESSAO_DURACAO)
        self.assertTrue(cookie['httponly'])
        self.assertEqual(cookie['samesite'], 'Strict')
        self.assertNotIn('senha-exclusiva-de-teste', cookie.value)

        consulta = self.client.post(self.url, dados)
        consultar.assert_called_once_with('CxA42')
        self.assertContains(consulta, 'Cliente Exemplo')
        self.assertContains(consulta, 'Reembolsado')
        self.assertNotContains(consulta, 'status-pago')
        self.assertIn('no-store', consulta['Cache-Control'])
        html = consulta.content.decode()
        self.assertLess(html.index('value="sair"'), html.index('<h1>Confirmar pedido</h1>'))
        self.assertLess(html.index('data-pwa-install'), html.index('<h1>Confirmar pedido</h1>'))

        self.assertRedirects(self.client.post(self.url, {'acao': 'sair'}), self.url)
        self.assertFalse(SessionStore().exists(cookie.value))
        self.assertContains(self.client.get(self.url), 'type="password"')

    @override_settings(AXES_FAILURE_LIMIT=2)
    def test_limita_tentativas_sem_gravar_senha(self):
        dados = {'acao': 'entrar', 'password': 'senha-errada-nao-gravar'}
        self.assertContains(self.client.post(self.url, dados), 'Senha incorreta', status_code=401)
        self.assertFalse(AccessAttempt.objects.filter(post_data__contains=dados['password']).exists())
        self.client.post(self.url, dados)
        resposta = self.client.post(self.url, {'acao': 'entrar', 'password': 'senha-exclusiva-de-teste'})
        self.assertEqual(resposta.status_code, 429)
        self.assertNotIn(COOKIE, resposta.cookies)

    def test_formulario_exige_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url, {'acao': 'entrar', 'password': 'senha-exclusiva-de-teste'}).status_code, 403)

    @override_settings(MENTORIA_WHATSAPP='5564992915026')
    @patch('app.pedidos_views.tem_compra_aprovada', return_value=True)
    def test_abre_whatsapp_so_apos_confirmar_a_compra(self, confirmar):
        url = reverse('iniciar-mentoria')
        self.assertContains(self.client.get(url), 'E-mail usado na compra')
        confirmar.assert_not_called()
        resposta = self.client.post(url, {'email_compra': 'cliente@example.com'})
        confirmar.assert_called_once_with('cliente@example.com')
        destino = urlsplit(resposta['Location'])
        self.assertEqual((destino.netloc, destino.path), ('wa.me', '/5564992915026'))
        self.assertEqual(parse_qs(destino.query)['text'], [
            'Oi, acabei de comprar a mentoria e gostaria de saber mais.',
        ])

    @override_settings(MENTORIA_WHATSAPP='5564992915026', AXES_FAILURE_LIMIT=2)
    @patch('app.pedidos_views.tem_compra_aprovada', return_value=False)
    def test_compra_ausente_limita_tentativas_sem_gravar_email(self, confirmar):
        url = reverse('iniciar-mentoria')
        dados = {'email_compra': 'cliente@example.com'}
        self.assertContains(self.client.post(url, dados), 'Não encontramos uma compra aprovada')
        self.assertFalse(AccessAttempt.objects.filter(post_data__contains=dados['email_compra']).exists())
        self.client.post(url, dados)
        self.assertEqual(self.client.post(url, dados).status_code, 429)
        self.assertEqual(confirmar.call_count, 2)

    @override_settings(MENTORIA_WHATSAPP='5564992915026')
    @patch('app.pedidos_views.tem_compra_aprovada', side_effect=cakto.CaktoIndisponivel)
    def test_consulta_fora_do_ar_nao_e_tratada_como_compra_ausente(self, confirmar):
        url = reverse('iniciar-mentoria')
        resposta = self.client.post(url, {'email_compra': 'cliente@example.com'})
        self.assertContains(resposta, 'consulta à Cakto está indisponível', status_code=503)
        self.assertNotContains(resposta, 'Não encontramos uma compra', status_code=503)
        self.assertFalse(AccessAttempt.objects.exists())
        confirmar.assert_called_once()

    @override_settings(CAKTO_MENTORIA_PRODUTO_ID='produto-mentoria')
    @patch('app.cakto._token', return_value='token-de-teste')
    @patch('app.cakto._json')
    def test_api_filtra_por_email_status_e_produto(self, requisicao, _token):
        valido = {
            'status': 'paid', 'product': {'id': 'produto-mentoria'},
            'customer': {'email': 'Cliente@Example.com'},
        }
        requisicao.side_effect = [
            {'results': [
                {**valido, 'status': 'refunded'},
                {**valido, 'product': {'id': 'outro-produto'}},
                {**valido, 'customer': {'email': 'outro@example.com'}},
            ], 'next': 'https://api.cakto.com.br/public_api/orders/?page=2'},
            {'results': [valido]},
        ]
        self.assertTrue(cakto.tem_compra_aprovada('cliente@example.com'))
        filtros = parse_qs(urlsplit(requisicao.call_args.args[0].full_url).query)
        self.assertEqual(filtros['customer'], ['cliente@example.com'])
        self.assertEqual(filtros['product'], ['produto-mentoria'])
        self.assertEqual(filtros['status'], ['paid'])
        self.assertEqual(filtros['page'], ['2'])

    @override_settings(CAKTO_MENTORIA_PRODUTO_ID='produto-mentoria')
    @patch('app.cakto._token', return_value='token-de-teste')
    @patch('app.cakto._json')
    def test_api_confere_referencia_e_produto(self, requisicao, _token):
        requisicao.side_effect = [
            {'results': [
                {'refId': 'CxA42', 'product': {'id': 'outro'}},
                {'refId': 'CxA420', 'product': {'id': 'produto-mentoria'}},
            ]},
            {'results': [{
                'refId': 'CxA42', 'product': {'id': 'produto-mentoria', 'name': 'Mentoria'},
                'status': 'paid', 'customer': {'name': 'Cliente', 'phone': '61999990000', 'docNumber': 'privado'},
            }]},
        ]
        pedido = cakto.consultar_pedido('CxA42')
        self.assertEqual(pedido['status'], 'paid')
        self.assertEqual(pedido['telefone'], '61999990000')
        self.assertNotIn('docNumber', pedido)
        consultas = [parse_qs(urlsplit(call.args[0].full_url).query) for call in requisicao.call_args_list]
        self.assertEqual(consultas, [
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['BRL']},
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['USD']},
        ])
