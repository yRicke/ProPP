from secrets import choice

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import IntegrityError, models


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
        'matrícula', max_length=MATRICULA_LENGTH, unique=True,
        default=generate_matricula, validators=[validate_matricula], editable=False,
    )

    @classmethod
    def for_user(cls, user, telefone=''):
        perfil = getattr(user, 'perfil', None)
        if perfil is not None:
            return perfil
        for _ in range(5):
            matricula = generate_matricula()
            try:
                perfil, _ = cls.objects.get_or_create(
                    user_id=user.pk, defaults={'telefone': telefone, 'matricula': matricula},
                )
                return perfil
            except IntegrityError:
                if not cls.objects.filter(matricula=matricula).exists():
                    raise
        raise IntegrityError('Não foi possível gerar uma matrícula única.')

    def __str__(self):
        return self.matricula
