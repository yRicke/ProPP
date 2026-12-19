from django.conf import settings
from django.test import SimpleTestCase, override_settings
from django.urls import reverse


@override_settings(SECURE_SSL_REDIRECT=False)
class MentoriaRoutesTests(SimpleTestCase):
    def test_landing_compra_direto_na_cakto(self):
        url = settings.CAKTO_CHECKOUT_URL
        landing = self.client.get(reverse('landing'))
        self.assertContains(landing, f'href="{url}"', count=5)
        self.assertContains(landing, 'Pagamento Confirmado')
        self.assertContains(landing, 'href="/iniciar-mentoria/"')
        self.assertRedirects(self.client.get(reverse('checkout')), url, fetch_redirect_response=False)
        for path in ('/entrar/', '/cadastro/', '/sair/', '/webhooks/mercado-pago/', '/admin/'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)
