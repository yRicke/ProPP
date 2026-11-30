from uuid import uuid4

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import BaseUserCreationForm
from django.contrib.auth.models import User
from django.db import transaction
from django.views.decorators.debug import sensitive_variables

from .authentication import users_with_email
from .models import MATRICULA_LENGTH, Perfil, validate_matricula, validate_phone


DUPLICATE_EMAIL = 'Já existe uma conta com este e-mail.'


class UniqueEmailMixin:
    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if email and users_with_email(email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(DUPLICATE_EMAIL, code='duplicate_email')
        return email


class CadastroForm(UniqueEmailMixin, BaseUserCreationForm):
    first_name = forms.CharField(
        label='Nome completo', max_length=150,
        widget=forms.TextInput(attrs={'autocomplete': 'name'}),
    )
    email = forms.EmailField(
        label='E-mail', max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'email'}),
    )
    telefone = forms.CharField(
        label='Telefone com DDD', max_length=24, validators=[validate_phone],
        widget=forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel'}),
    )

    class Meta:
        model = User
        fields = ('first_name', 'email', 'telefone')

    @transaction.atomic
    def create_account(self):
        user = self.save(commit=False)
        user.username = uuid4().hex
        user.save()
        Perfil.for_user(user, self.cleaned_data['telefone'])
        return user


class EmailLoginForm(forms.Form):
    email = forms.EmailField(
        label='E-mail', max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Senha', strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    @sensitive_variables('password', 'data')
    def clean(self):
        data = super().clean()
        email, password = data.get('email'), data.get('password')
        if email and password:
            self.user = authenticate(self.request, email=email.lower(), password=password)
            if self.user is None:
                raise forms.ValidationError('E-mail ou senha inválidos.', code='invalid_login')
        return data

    def get_user(self):
        return self.user


class MatriculaForm(forms.Form):
    matricula = forms.CharField(
        label='Código da matrícula', max_length=MATRICULA_LENGTH,
        widget=forms.TextInput(attrs={'autocomplete': 'off', 'autocapitalize': 'characters'}),
    )

    def clean_matricula(self):
        codigo = self.cleaned_data['matricula']
        if not codigo.isascii():
            raise forms.ValidationError(validate_matricula.message)
        validate_matricula(codigo.upper())
        return codigo.upper()
