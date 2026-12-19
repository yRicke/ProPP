from django.conf import settings
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(SECURE_SSL_REDIRECT=False)
class MentoriaRoutesTests(TestCase):
    def test_landing_compra_direto_na_cakto(self):
        url = settings.CAKTO_CHECKOUT_URL
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, f'href="{url}"', count=5)
        self.assertContains(landing, 'Pagamento Confirmado')
        self.assertContains(landing, 'href="/iniciar-mentoria/"')
        self.assertRedirects(self.client.get(reverse('checkout')), url, fetch_redirect_response=False)
        for path in ('/entrar/', '/cadastro/', '/sair/', '/webhooks/mercado-pago/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_admin_permanece_acessivel_com_usuario(self):
        password = 'Um-treino@72-Seguro'
        staff = User.objects.create_superuser('admin-original', 'staff@example.com', password)
        response = self.client.post(reverse('admin:login'), {
            'username': staff.username, 'password': password, 'next': reverse('admin:index'),
        })
        self.assertRedirects(response, reverse('admin:index'))
        self.assertEqual(self.client.get(reverse('admin:auth_user_changelist')).status_code, 200)
        self.assertEqual(self.client.get('/admin/matriculas/').status_code, 404)

    def test_banco_preserva_unicidade_de_email(self):
        User.objects.create_user(username='one', email='joao@example.com')
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username='two', email='JOAO@example.com')
        User.objects.create_user(username='without-email')
        User.objects.create_user(username='also-without-email')
