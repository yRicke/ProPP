"""
URL configuration for setup project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView
from app import error_views, pedidos_views, views

handler400 = "app.error_views.bad_request"
handler403 = "app.error_views.permission_denied"
handler404 = "app.error_views.page_not_found"
handler500 = "app.error_views.server_error"

urlpatterns = [
    path('admin/pedidos/', admin.site.admin_view(pedidos_views.consultar_pedido_admin), name='admin-pedidos'),
    path('admin/', admin.site.urls),
    path('', views.landing, name='landing'),
    path('landing/', views.landing, name='landing-alias'),
    path('checkout/', views.checkout, name='checkout'),
    path('confirmar-pedido/', pedidos_views.confirmar_pedido, name='confirmar-pedido'),
    path('confirmar-pedido/sw.js', TemplateView.as_view(
        template_name='pwa/pedidos-sw.js', content_type='text/javascript',
    ), name='pedidos-service-worker'),
    path('iniciar-mentoria/', pedidos_views.iniciar_mentoria, name='iniciar-mentoria'),
]

if settings.DEBUG:
    urlpatterns += [
        path("preview/erros/<int:status_code>/", error_views.preview, name="error-preview"),
    ]
