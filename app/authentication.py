from ipaddress import ip_address

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models.functions import Lower
from django.views.decorators.debug import sensitive_variables


def users_with_email(email):
    return User.objects.exclude(email='').alias(email_normalizado=Lower('email')).filter(
        email_normalizado=email,
    )


class EmailBackend(ModelBackend):
    @sensitive_variables('password')
    def authenticate(self, request, email=None, password=None, **kwargs):
        if not email or password is None:
            return None
        try:
            user = users_with_email(email).get()
        except User.DoesNotExist:
            User().set_password(password)
        else:
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        return None


def attempt_username(request, credentials):
    credentials = credentials or request.POST
    identifier = credentials.get('email') or credentials.get('username')
    if identifier:
        return identifier.strip().lower()
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        return (user.email or user.username).lower()
    return None


def vercel_client_ip(request):
    client_ip = request.headers.get('X-Vercel-Forwarded-For', '')
    try:
        return str(ip_address(client_ip))
    except ValueError:
        return request.META.get('REMOTE_ADDR')
