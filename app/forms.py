from django import forms

from .authentication import users_with_email


DUPLICATE_EMAIL = 'Já existe uma conta com este e-mail.'


class UniqueEmailMixin:
    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if email and users_with_email(email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(DUPLICATE_EMAIL, code='duplicate_email')
        return email
