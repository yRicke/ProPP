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
    def test_prepara_mensagem_com_referencia_no_whatsapp(self):
        url = reverse('iniciar-mentoria')
        self.assertContains(self.client.get(url), 'Número do pedido')
        resposta = self.client.post(url, {'pedido': '#CxA42'})
        destino = urlsplit(resposta['Location'])
        self.assertEqual((destino.netloc, destino.path), ('wa.me', '/5564992915026'))
        self.assertIn('#CxA42', parse_qs(destino.query)['text'][0])
        self.assertEqual(self.client.post(url, {'pedido': 'x&text=outro'}).status_code, 200)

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
