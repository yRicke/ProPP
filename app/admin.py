from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.contrib.auth.models import User

from .forms import UniqueEmailMixin
from .models import Perfil


class AdminCadastroForm(UniqueEmailMixin, AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        fields = ('username', 'first_name', 'email')


class AdminEditarUsuarioForm(UniqueEmailMixin, UserChangeForm):
    pass


class PerfilInline(admin.StackedInline):
    model = Perfil
    fields = ('telefone', 'matricula', 'pagamento_confirmado')
    readonly_fields = ('matricula', 'pagamento_confirmado')
    can_delete = False


admin.site.unregister(User)
admin.site.index_template = 'accounts/admin_index.html'


@admin.register(User)
class ProUserAdmin(UserAdmin):
    form = AdminEditarUsuarioForm
    add_form = AdminCadastroForm
    inlines = (PerfilInline,)
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'first_name', 'email', 'usable_password', 'password1', 'password2'),
        }),
    )
    search_fields = (*UserAdmin.search_fields, 'perfil__matricula')
