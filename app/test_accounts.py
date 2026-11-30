from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Perfil


PASSWORD = 'Um-treino@72-Seguro'
MODEL_BACKEND = 'django.contrib.auth.backends.ModelBackend'


@override_settings(SECURE_SSL_REDIRECT=False, MENTORIA_WHATSAPP='5564992915026')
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
        self.assertRegex(user.perfil.matricula, r'^[A-Z0-9]{5}$')
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, user.perfil.matricula)
        self.assertContains(landing, self.cadastro_data['telefone'])
        self.assertIn('private', landing.headers['Cache-Control'])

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

    def test_registration_retries_matricula_collision(self):
        profile = Perfil.objects.create(user=User.objects.create_user(username='one'))
        spare = 'AC456' if profile.matricula != 'AC456' else 'BD789'
        with patch('app.models.generate_matricula', side_effect=[profile.matricula, spare]):
            self.assertRedirects(self.cadastrar(), self.checkout)
        self.assertEqual(User.objects.get(email='joao@example.com').perfil.matricula, spare)

    def test_checkout_requires_csrf_and_confirms_via_whatsapp(self):
        strict_client = Client(enforce_csrf_checks=True)
        self.assertEqual(strict_client.post(self.cadastro, self.cadastro_data).status_code, 403)
        self.cadastrar()
        user = User.objects.get(email='joao@example.com')
        strict_client.force_login(user, backend=MODEL_BACKEND)
        checkout = strict_client.get(self.checkout)
        self.assertContains(checkout, 'simulação e não gera cobrança')
        self.assertEqual(strict_client.post(self.checkout).status_code, 403)
        response = strict_client.post(self.checkout, {
            'csrfmiddlewaretoken': strict_client.cookies['csrftoken'].value,
        })
        self.assertEqual(response.status_code, 302)
        destination = urlsplit(response.url)
        self.assertEqual((destination.scheme, destination.netloc, destination.path),
                         ('https', 'wa.me', '/5564992915026'))
        message = parse_qs(destination.query)['text'][0]
        self.assertIn(f'João Alencar, matrícula {user.perfil.matricula}', message)
        self.assertIn('mentoria PRO', message)
        self.assertNotIn(user.email, message)

    @override_settings(MENTORIA_WHATSAPP='')
    def test_checkout_handles_missing_number(self):
        self.cadastrar()
        response = self.client.post(self.checkout)
        self.assertContains(response, 'temporariamente indisponível', status_code=503)

    def test_only_active_staff_can_look_up_matriculas(self):
        self.cadastrar()
        user = User.objects.get(email='joao@example.com')
        code = user.perfil.matricula.lower()
        admin_login = f"{reverse('admin:login')}?next={self.verificar}"
        self.assertRedirects(self.client.post(self.verificar, {'matricula': code}), admin_login)
        self.client.logout()
        self.assertRedirects(self.client.get(self.verificar), admin_login)
        staff = User.objects.create_user(username='staff', is_staff=True)
        self.client.force_login(staff, backend=MODEL_BACKEND)
        result = self.client.post(self.verificar, {'matricula': f' {code} '})
        self.assertContains(result, user.email)
        self.assertContains(result, user.perfil.telefone)
        self.assertIn('no-store', result.headers['Cache-Control'])
        missing = 'ZZZZZ' if code != 'zzzzz' else 'AAAAA'
        self.assertContains(
            self.client.post(self.verificar, {'matricula': missing}), 'Matrícula não encontrada.',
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
