from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from axes.models import AccessAttempt
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from . import cakto


@override_settings(SECURE_SSL_REDIRECT=False)
class ConferenciaPedidoTests(TestCase):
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

    @override_settings(AXES_FAILURE_LIMIT=2)
    @patch('app.pedidos_views.consultar_pedido', return_value=None)
    def test_limita_tentativas_sem_gravar_referencia(self, consultar):
        dados = {'pedido': 'REFERENCIA-NAO-GRAVAR'}
        self.assertContains(self.client.post(self.url, dados), 'Pedido da mentoria não encontrado')
        self.assertFalse(AccessAttempt.objects.filter(post_data__contains=dados['pedido']).exists())
        self.client.post(self.url, dados)
        self.assertEqual(self.client.post(self.url, dados).status_code, 429)
        self.assertEqual(consultar.call_count, 2)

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


@override_settings(SECURE_SSL_REDIRECT=False)
class AdminPedidoTests(TestCase):
    def setUp(self):
        self.url = reverse('admin-pedidos')
        self.staff = User.objects.create_user(
            username='gerente', password='senha-segura-teste', is_staff=True,
        )
        self.comum = User.objects.create_user(
            username='aluno', password='senha-segura-teste', is_staff=False,
        )

    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_acesso_sem_autorizacao_redireciona_para_login_admin(self, consultar):
        login_url = reverse('admin:login')
        esperado = f'{login_url}?next={self.url}'

        self.assertRedirects(self.client.get(self.url), esperado, fetch_redirect_response=False)
        self.assertRedirects(
            self.client.post(self.url, {'pedido': 'CxA42'}), esperado, fetch_redirect_response=False,
        )

        self.client.force_login(self.comum)
        self.assertRedirects(self.client.get(self.url), esperado, fetch_redirect_response=False)
        self.assertRedirects(
            self.client.post(self.url, {'pedido': 'CxA42'}), esperado, fetch_redirect_response=False,
        )
        consultar.assert_not_called()

    @patch('app.pedidos_views.consultar_pedido_com_contato')
    def test_consulta_admin_mostra_dados_de_contato(self, consultar):
        consultar.return_value = {
            'referencia': 'CxA42',
            'status': 'paid',
            'nome': 'Cliente Exemplo',
            'telefone': '61999990000',
            'email': 'cliente@example.com',
        }
        self.client.force_login(self.staff)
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

    @patch('app.pedidos_views.consultar_pedido_com_contato', return_value=None)
    def test_consulta_admin_pedido_inexistente(self, consultar):
        self.client.force_login(self.staff)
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
        self.client.force_login(self.staff)
        resposta = self.client.post(self.url, {'pedido': 'CxA42'})
        self.assertContains(resposta, 'Pedido #CxA42')
        self.assertContains(resposta, 'Pago')
        self.assertContains(resposta, 'Dados de contato indisponíveis')
        self.assertNotContains(resposta, 'Pedido da mentoria não encontrado')
        self.assertNotContains(resposta, 'Não foi possível consultar a Cakto')

    @patch('app.pedidos_views.consultar_pedido_com_contato', side_effect=cakto.CaktoIndisponivel)
    def test_consulta_admin_falha_api(self, consultar):
        self.client.force_login(self.staff)
        resposta = self.client.post(self.url, {'pedido': 'CxA42'})
        consultar.assert_called_once_with('CxA42')
        self.assertContains(resposta, 'Não foi possível consultar a Cakto', status_code=503)
        self.assertNotContains(resposta, 'Pedido da mentoria não encontrado', status_code=503)
        self.assertNotContains(resposta, 'Dados de contato indisponíveis', status_code=503)

    def test_consulta_admin_exige_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        self.assertEqual(client.post(self.url, {'pedido': 'CxA42'}).status_code, 403)
