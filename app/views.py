from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import RedirectURLMixin
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods
from django.views.generic import FormView

from .authentication import users_with_email
from .forms import DUPLICATE_EMAIL, CadastroForm, MatriculaForm
from .landing_content import LANDING_CONTEXT
from .models import Perfil


@never_cache
def landing(request):
    return render(request, "landing.html", {**LANDING_CONTEXT, 'landing_page': True})


@method_decorator([sensitive_post_parameters(), csrf_protect, never_cache], name='dispatch')
class CadastroView(RedirectURLMixin, FormView):
    template_name = 'accounts/cadastro.html'
    form_class = CadastroForm
    next_page = 'landing'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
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


@never_cache
@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def checkout(request):
    number = settings.MENTORIA_WHATSAPP
    if request.method == 'POST' and number:
        perfil = Perfil.for_user(request.user)
        name = request.user.get_full_name() or request.user.username
        message = (
            f'Olá! Sou {name}, matrícula {perfil.matricula}. '
            'Acabei de confirmar minha inscrição na mentoria PRO '
            'e gostaria de saber quais são os próximos passos.'
        )
        return redirect(f'https://wa.me/{number}?{urlencode({"text": message})}')

    return render(
        request, 'accounts/checkout.html', {'whatsapp_configured': bool(number)},
        status=503 if request.method == 'POST' else 200,
    )


@require_http_methods(['GET', 'HEAD', 'POST'])
def verificar_matricula(request):
    form = MatriculaForm(request.POST if request.method == 'POST' else None)
    perfil = None
    searched = form.is_bound and form.is_valid()
    if searched:
        perfil = Perfil.objects.select_related('user').filter(
            matricula=form.cleaned_data['matricula'],
        ).first()
    return render(
        request, 'accounts/matricula.html',
        {'form': form, 'perfil': perfil, 'searched': searched},
    )
