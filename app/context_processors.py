from django.conf import settings
from django.urls import reverse

from .mentoria import contato_whatsapp


def contact(request):
    return {'contact_email': 'contato@proprevencaoeperformance.com.br'}


def mentoria(request):
    whatsapp = contato_whatsapp(request.user)
    return {
        'mentoria_whatsapp': whatsapp,
        'mentoria_cta_url': whatsapp['url'] if whatsapp else (settings.CAKTO_CHECKOUT_URL or reverse('checkout')),
    }
