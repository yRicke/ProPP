from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.test import Client, SimpleTestCase, override_settings
from django.urls import reverse

from . import cakto


@override_settings(SECURE_SSL_REDIRECT=False)
class ConferenciaPedidoTests(SimpleTestCase):
    def setUp(self):
        self.url = reverse('confirmar-pedido')

    @patch('app.pedidos_views.consultar_pedido')
    def test_consulta_publica_mostra_status_sem_dados_pessoais(self, consultar):
        consultar.return_value = {
            'referencia': 'CxA42', 'status': 'refunded', 'nome': 'Cliente Exemplo',
            'email': 'cliente@example.com', 'telefone': '61999990000',
        }
        pagina = self.client.get(self.url)
        self.assertContains(pagina, 'name="pedido"')
        self.assertNotContains(pagina, 'type="password"')
        self.assertNotContains(pagina, '>Sair<')
        self.assertLess(pagina.content.index(b'data-pwa-install'), pagina.content.index(b'<h1>Confirmar pedido</h1>'))
        consultar.assert_not_called()

        consulta = self.client.post(self.url, {'pedido': '#CxA42'})
        consultar.assert_called_once_with('CxA42')
        self.assertContains(consulta, 'Pedido #CxA42')
        self.assertContains(consulta, 'Reembolsado')
        for dado in ('Cliente Exemplo', 'cliente@example.com', '61999990000'):
            self.assertNotContains(consulta, dado)
        self.assertNotContains(consulta, 'status-pago')
        self.assertIn('no-store', consulta['Cache-Control'])

    @patch('app.pedidos_views.consultar_pedido', return_value=None)
    def test_pedido_inexistente_no_publico(self, consultar):
        self.assertContains(self.client.post(self.url, {'pedido': 'NAOEXISTE'}), 'Pedido da mentoria não encontrado')
        consultar.assert_called_once_with('NAOEXISTE')

    def test_formulario_exige_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url, {'pedido': 'CxA42'}).status_code, 403)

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

    @override_settings(MENTORIA_WHATSAPP='5564992915026')
    @patch('app.pedidos_views.tem_compra_aprovada', return_value=False)
    def test_compra_ausente_informa_erro(self, confirmar):
        url = reverse('iniciar-mentoria')
        resposta = self.client.post(url, {'email_compra': 'cliente@example.com'})
        self.assertContains(resposta, 'Não encontramos uma compra aprovada')
        confirmar.assert_called_once_with('cliente@example.com')

    @override_settings(MENTORIA_WHATSAPP='5564992915026')
    @patch('app.pedidos_views.tem_compra_aprovada', side_effect=cakto.CaktoIndisponivel)
    def test_consulta_fora_do_ar_nao_e_tratada_como_compra_ausente(self, confirmar):
        url = reverse('iniciar-mentoria')
        resposta = self.client.post(url, {'email_compra': 'cliente@example.com'})
        self.assertContains(resposta, 'consulta à Cakto está indisponível', status_code=503)
        self.assertNotContains(resposta, 'Não encontramos uma compra', status_code=503)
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
        self.assertEqual(pedido, {'referencia': 'CxA42', 'status': 'paid'})
        consultas = [parse_qs(urlsplit(call.args[0].full_url).query) for call in requisicao.call_args_list]
        self.assertEqual(consultas, [
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['BRL']},
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['USD']},
        ])

    @override_settings(CAKTO_MENTORIA_PRODUTO_ID='produto-mentoria')
    @patch('app.cakto._token', return_value='token-de-teste')
    @patch('app.cakto._json')
    def test_api_admin_retorna_somente_campos_autorizados(self, requisicao, _token):
        requisicao.side_effect = [
            {'results': [
                {'refId': 'CxA42', 'product': {'id': 'outro'}, 'customer': {'name': 'Outro'}},
                {'refId': 'CxA420', 'product': {'id': 'produto-mentoria'}, 'customer': {'name': 'Parcial'}},
            ]},
            {'results': [{
                'refId': 'CxA42',
                'product': {'id': 'produto-mentoria', 'name': 'Mentoria'},
                'status': 'paid',
                'amount': 997,
                'customer': {
                    'name': ' Cliente Exemplo ',
                    'phone': '61999990000',
                    'email': 'cliente@example.com',
                    'docNumber': 'privado',
                },
            }]},
        ]
        pedido = cakto.consultar_pedido_com_contato('CxA42')
        self.assertEqual(pedido, {
            'referencia': 'CxA42',
            'status': 'paid',
            'nome': 'Cliente Exemplo',
            'telefone': '61999990000',
            'email': 'cliente@example.com',
        })
        consultas = [parse_qs(urlsplit(call.args[0].full_url).query) for call in requisicao.call_args_list]
        self.assertEqual(consultas, [
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['BRL']},
            {'refId': ['CxA42'], 'product': ['produto-mentoria'], 'currency': ['USD']},
        ])


@override_settings(SECURE_SSL_REDIRECT=False, PEDIDOS_ADMIN_SENHA='senha-gerente-teste')
class AdminPedidoTests(SimpleTestCase):
    def setUp(self):
        self.url = reverse('admin-pedidos')

    def _autorizar(self):
        resposta = self.client.post(self.url, {'senha': 'senha-gerente-teste'})
        self.assertRedirects(resposta, self.url, fetch_redirect_response=False)

    @override_settings(PEDIDOS_ADMIN_SENHA='')
    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_sem_senha_configurada_desativa_consulta_privada(self, consultar):
        resposta = self.client.get(self.url)
        self.assertContains(resposta, 'ainda não está disponível', status_code=503)
        consultar.assert_not_called()

    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_acesso_sem_autorizacao_pede_senha_sem_consultar_api(self, consultar):
        pagina = self.client.get(self.url)
        self.assertContains(pagina, 'type="password"')
        self.assertNotContains(pagina, 'name="pedido"')

        erro = self.client.post(self.url, {'senha': 'errada'})
        self.assertContains(erro, 'Senha incorreta.')
        self.assertNotContains(erro, 'name="pedido"')
        consultar.assert_not_called()

    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_consulta_admin_mostra_dados_de_contato_e_permite_sair(self, consultar):
        consultar.return_value = {
            'referencia': 'CxA42',
            'status': 'paid',
            'nome': 'Cliente Exemplo',
            'telefone': '61999990000',
            'email': 'cliente@example.com',
        }
        self._autorizar()
        pagina = self.client.get(self.url)
        self.assertContains(pagina, 'name="pedido"')
        consultar.assert_not_called()

        consulta = self.client.post(self.url, {'pedido': '#CxA42'})
        consultar.assert_called_once_with('CxA42')
        self.assertContains(consulta, 'Pedido #CxA42')
        self.assertContains(consulta, 'Pago')
        self.assertContains(consulta, 'Cliente Exemplo')
        self.assertContains(consulta, '61999990000')
        self.assertContains(consulta, 'cliente@example.com')
        self.assertIn('no-store', consulta['Cache-Control'])

        saida = self.client.post(self.url, {'acao': 'sair'})
        self.assertRedirects(saida, self.url, fetch_redirect_response=False)
        self.assertContains(self.client.get(self.url), 'type="password"')

    @patch('app.pedidos_views.consultar_pedido_com_contato', return_value=None)
    def test_consulta_admin_pedido_inexistente(self, consultar):
        self._autorizar()
        resposta = self.client.post(self.url, {'pedido': 'NAOEXISTE'})
        consultar.assert_called_once_with('NAOEXISTE')
        self.assertContains(resposta, 'Pedido da mentoria não encontrado')
        self.assertNotContains(resposta, 'Dados de contato indisponíveis')
        self.assertNotContains(resposta, 'Não foi possível consultar a Cakto')

    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_consulta_admin_dados_contato_indisponiveis(self, consultar):
        consultar.return_value = {
            'referencia': 'CxA42',
            'status': 'paid',
            'nome': None,
            'telefone': None,
            'email': None,
        }
        self._autorizar()
        resposta = self.client.post(self.url, {'pedido': 'CxA42'})
        self.assertContains(resposta, 'Pedido #CxA42')
        self.assertContains(resposta, 'Pago')
        self.assertContains(resposta, 'Dados de contato indisponíveis')
        self.assertNotContains(resposta, 'Pedido da mentoria não encontrado')
        self.assertNotContains(resposta, 'Não foi possível consultar a Cakto')

    @patch('app.pedidos_views.consultar_pedido_com_contato', side_effect=cakto.CaktoIndisponivel)
    def test_consulta_admin_falha_api(self, consultar):
        self._autorizar()
        resposta = self.client.post(self.url, {'pedido': 'CxA42'})
        consultar.assert_called_once_with('CxA42')
        self.assertContains(resposta, 'Não foi possível consultar a Cakto', status_code=503)
        self.assertNotContains(resposta, 'Pedido da mentoria não encontrado', status_code=503)
        self.assertNotContains(resposta, 'Dados de contato indisponíveis', status_code=503)

    def test_consulta_admin_exige_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url, {'senha': 'senha-gerente-teste'}).status_code, 403)
