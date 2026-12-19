from django.conf import settings
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .landing_content import LANDING_CONTEXT


@never_cache
def landing(request):
    return render(request, 'landing.html', {
        **LANDING_CONTEXT,
        'landing_page': True,
        'mentoria_cta_url': settings.CAKTO_CHECKOUT_URL,
    })


@require_safe
def checkout(request):
    return redirect(settings.CAKTO_CHECKOUT_URL)
