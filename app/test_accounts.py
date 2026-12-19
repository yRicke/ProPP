from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse

PASSWORD = 'Um-treino@72-Seguro'
MODEL_BACKEND = 'django.contrib.auth.backends.ModelBackend'


@override_settings(SECURE_SSL_REDIRECT=False, MENTORIA_WHATSAPP='5564992915026', CAKTO_CHECKOUT_URL='')
class MentoriaAccountTests(TestCase):
    def setUp(self):
        self.checkout = reverse('checkout')
        self.login = reverse('login')
        self.cadastro = reverse('cadastro')
        self.verificar = reverse('verificar-matricula')
        self.cadastro_data = {
            'first_name': 'João Alencar',
            'email': 'Joao@EXAMPLE.COM',
            'telefone': '(64) 99999-0000',
            'password1': PASSWORD,
            'password2': PASSWORD,
            'next': self.checkout,
        }

    def cadastrar(self):
        return self.client.post(self.cadastro, self.cadastro_data)

    @override_settings(CAKTO_CHECKOUT_URL='')
    def test_cta_and_registration_preserve_checkout_destination(self):
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, f'href="{self.checkout}"', count=5)
        self.assertNotContains(landing, 'SharkPays')
        self.assertRedirects(
            self.client.get(self.checkout), f'{self.login}?next={self.checkout}',
        )
        login = self.client.get(self.login, {'next': self.checkout})
        self.assertContains(login, f'{self.cadastro}?next=%2Fcheckout%2F')

        self.assertRedirects(self.cadastrar(), self.checkout)
        user = User.objects.get(email='joao@example.com')
        self.assertEqual(user.get_full_name(), self.cadastro_data['first_name'])
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertIsNone(user.perfil.matricula)

        self.assertIsNone(user.perfil.pagamento_confirmado)
        landing = self.client.get(reverse('landing'))
        self.assertNotContains(landing, 'profile-data__code')
        self.assertNotContains(landing, 'https://wa.me/')
        self.assertNotContains(landing, self.cadastro_data['telefone'])
        self.assertIn('private', landing.headers['Cache-Control'])

    @override_settings(CAKTO_CHECKOUT_URL='https://pay.cakto.com.br/344c637_1504434')
    def test_cta_abre_checkout_cakto_direto(self):
        url = 'https://pay.cakto.com.br/344c637_1504434'
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, f'href="{url}"', count=5)
        self.assertContains(landing, 'O que acontece depois da compra?')
        self.assertContains(landing, 'Pagamento Confirmado')
        self.assertContains(landing, 'href="/iniciar-mentoria/"')
        self.assertNotContains(landing, 'href="/entrar/"')
        self.assertNotContains(landing, 'href="/cadastro/"')
        self.assertRedirects(self.client.get(self.checkout), url, fetch_redirect_response=False)
        self.assertRedirects(self.client.get(self.login), reverse('landing'))
        self.assertRedirects(self.cadastrar(), reverse('landing'))
        self.assertFalse(User.objects.exists())

    def test_case_insensitive_login_and_post_only_logout(self):
        self.cadastrar()
        logout = reverse('logout')
        self.assertEqual(self.client.get(logout).status_code, 405)
        self.assertRedirects(self.client.post(logout), reverse('landing'))
        response = self.client.post(self.login, {
            'email': 'JOAO@example.com', 'password': PASSWORD, 'next': self.checkout,
        })
        self.assertRedirects(response, self.checkout)

    def test_django_staff_login_preserves_existing_username(self):
        staff = User.objects.create_superuser('admin-original', 'staff@example.com', PASSWORD)
        response = self.client.post(reverse('admin:login'), {
            'username': staff.username, 'password': PASSWORD, 'next': self.verificar,
        })
        self.assertRedirects(response, self.verificar)
        self.assertNotContains(self.client.get(self.verificar), 'Voltar à administração')
        for route in ('admin:index', 'admin:auth_user_changelist'):
            with self.subTest(route=route):
                self.assertContains(
                    self.client.get(reverse(route)),
                    f'<a href="{self.verificar}">Verificar matrícula</a> /',
                )

    def test_login_and_registration_reject_external_next(self):
        external = 'https://outro.example/checkout'
        response = self.client.post(self.cadastro, {**self.cadastro_data, 'next': external})
        self.assertRedirects(response, reverse('landing'))
        self.client.post(reverse('logout'))
        response = self.client.post(self.login, {
            'email': 'joao@example.com', 'password': PASSWORD, 'next': '//outro.example',
        })
        self.assertRedirects(response, reverse('landing'))

    def test_registration_rejects_duplicate_email_and_weak_password(self):
        self.cadastrar()
        self.client.post(reverse('logout'))
        response = self.client.post(self.cadastro, {
            **self.cadastro_data, 'email': 'JOAO@example.com',
        })
        self.assertFormError(response.context['form'], 'email', 'Já existe uma conta com este e-mail.')
        response = self.client.post(self.cadastro, {
            **self.cadastro_data, 'email': 'marina@example.com', 'password1': '123', 'password2': '123',
        })
        self.assertTrue(response.context['form'].has_error('password2'))
        self.assertEqual(User.objects.count(), 1)

    def test_database_enforces_email_uniqueness(self):
        User.objects.create_user(username='one', email='joao@example.com')
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username='two', email='JOAO@example.com')
        User.objects.create_user(username='without-email')
        User.objects.create_user(username='also-without-email')

    def test_registration_requires_csrf(self):
        strict_client = Client(enforce_csrf_checks=True)
        self.assertEqual(strict_client.post(self.cadastro, self.cadastro_data).status_code, 403)

    def test_only_active_staff_can_look_up_matriculas(self):
        self.cadastrar()
        code = 'AC456'
        admin_login = f"{reverse('admin:login')}?next={self.verificar}"
        self.assertRedirects(self.client.post(self.verificar, {'matricula': code}), admin_login)
        self.client.logout()
        self.assertRedirects(self.client.get(self.verificar), admin_login)
        staff = User.objects.create_user(username='staff', is_staff=True)
        self.client.force_login(staff, backend=MODEL_BACKEND)
        self.assertContains(
            self.client.post(self.verificar, {'matricula': code}), 'Matrícula não encontrada.',
        )

    @override_settings(AXES_FAILURE_LIMIT=2)
    def test_repeated_login_failures_trigger_a_temporary_lockout(self):
        self.cadastrar()
        self.client.logout()
        data = {'email': 'joao@example.com', 'password': 'errada'}
        self.assertContains(self.client.post(self.login, data), 'E-mail ou senha inválidos.')
        self.assertContains(
            self.client.post(self.login, {**data, 'email': 'JOAO@example.com'}),
            'Muitas tentativas', status_code=429,
        )
        self.assertEqual(self.client.post(
            self.login, {**data, 'password': PASSWORD}, REMOTE_ADDR='192.0.2.20',
        ).status_code, 429)
