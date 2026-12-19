from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, RedirectURLMixin
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods
from django.views.generic import FormView

from .authentication import users_with_email
from .forms import DUPLICATE_EMAIL, CadastroForm, EmailLoginForm, MatriculaForm
from .landing_content import LANDING_CONTEXT
from .models import Perfil


@never_cache
def landing(request):
    contexto = {**LANDING_CONTEXT, 'landing_page': True, 'checkout_cakto': bool(settings.CAKTO_CHECKOUT_URL)}
    if settings.CAKTO_CHECKOUT_URL:
        contexto.update(mentoria_cta_url=settings.CAKTO_CHECKOUT_URL, mentoria_whatsapp=None)
    return render(request, "landing.html", contexto)


class LoginMentoriaView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = EmailLoginForm

    def dispatch(self, request, *args, **kwargs):
        if settings.CAKTO_CHECKOUT_URL:
            return redirect('landing')
        return super().dispatch(request, *args, **kwargs)


@method_decorator([sensitive_post_parameters(), csrf_protect, never_cache], name='dispatch')
class CadastroView(RedirectURLMixin, FormView):
    template_name = 'accounts/cadastro.html'
    form_class = CadastroForm
    next_page = 'landing'

    def dispatch(self, request, *args, **kwargs):
        if settings.CAKTO_CHECKOUT_URL or request.user.is_authenticated:
            return redirect('landing')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(next=self.get_redirect_url(), **kwargs)

    def form_valid(self, form):
        try:
            user = form.create_account()
        except IntegrityError:
            if not users_with_email(form.cleaned_data['email']).exists():
                raise
            form.add_error('email', DUPLICATE_EMAIL)
            return self.form_invalid(form)
        login(self.request, user, backend='django.contrib.auth.backends.ModelBackend')
        return super().form_valid(form)


@require_http_methods(['GET', 'HEAD', 'POST'])
def verificar_matricula(request):
    form = MatriculaForm(request.POST if request.method == 'POST' else None)
    perfil = None
    searched = form.is_bound and form.is_valid()
    if searched:
        perfil = Perfil.objects.select_related('user', 'pagamento_confirmado').filter(
            matricula=form.cleaned_data['matricula'],
            pagamento_confirmado__ambiente=settings.MERCADO_PAGO_AMBIENTE,
            pagamento_confirmado__estado='pago',
        ).first()
    return render(
        request, 'accounts/matricula.html',
        {'form': form, 'perfil': perfil, 'searched': searched},
    )
