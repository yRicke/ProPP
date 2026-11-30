from secrets import choice
from uuid import uuid4

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q


MATRICULA_LENGTH = 5
MATRICULA_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
validate_matricula = RegexValidator(
    r'\A[A-Z0-9]{5}\Z',
    'Informe uma matrícula de 5 letras ou números.',
)
validate_phone = RegexValidator(
    r'\A\+?(?:[ ()-]*[0-9]){10,15}[ )]*\Z',
    'Informe um telefone válido com DDD.',
)


def generate_matricula():
    return ''.join(choice(MATRICULA_ALPHABET) for _ in range(MATRICULA_LENGTH))


class Perfil(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil',
    )
    telefone = models.CharField('telefone', max_length=24, blank=True, validators=[validate_phone])
    matricula = models.CharField(
        'matrícula', max_length=MATRICULA_LENGTH, unique=True, null=True,
        blank=True, validators=[validate_matricula], editable=False,
    )
    pagamento_confirmado = models.OneToOneField(
        'PedidoMentoria', on_delete=models.RESTRICT, null=True, blank=True, editable=False,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(matricula__isnull=True, pagamento_confirmado__isnull=True)
                | (Q(matricula__isnull=False, pagamento_confirmado__isnull=False) & ~Q(matricula='')),
                name='perfil_matricula_exige_pagamento',
            ),
        ]

    @property
    def mentoria_paga(self):
        pedido = self.pagamento_confirmado
        return (
            pedido is not None
            and pedido.ambiente == settings.MERCADO_PAGO_AMBIENTE
            and pedido.estado == PedidoMentoria.Estado.PAGO
        )

    @classmethod
    def for_user(cls, user, telefone=''):
        perfil, _ = cls.objects.get_or_create(user_id=user.pk, defaults={'telefone': telefone})
        return perfil

    def __str__(self):
        return self.matricula or str(self.user)


class PedidoMentoria(models.Model):
    class Estado(models.TextChoices):
        ABERTO = 'aberto', 'Aberto'
        PAGO = 'pago', 'Pago'
        ENCERRADO = 'encerrado', 'Encerrado'
        ESTORNADO = 'estornado', 'Estornado'

    referencia = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pedidos')
    ambiente = models.CharField(max_length=8)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    email_comprador = models.EmailField()
    url_publica = models.URLField(blank=True)
    ordem_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    checkout_url = models.URLField(max_length=1000, blank=True)
    estado = models.CharField(max_length=10, choices=Estado, default=Estado.ABERTO)
    criado_em = models.DateTimeField(auto_now_add=True)
    confirmado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'ambiente'), condition=Q(estado='aberto'),
                name='mentoria_um_pedido_aberto_por_ambiente',
            ),
        ]

    def __str__(self):
        return str(self.referencia)
