from django.conf import settings
from django.db import migrations


def preencher_perfis(apps, schema_editor):
    User = apps.get_model(settings.AUTH_USER_MODEL)
    Perfil = apps.get_model('app', 'Perfil')
    database = schema_editor.connection.alias
    perfis = Perfil.objects.using(database)
    for user_id in User.objects.using(database).values_list('pk', flat=True).iterator():
        perfil = Perfil(user_id=user_id)
        while perfis.filter(matricula=perfil.matricula).exists():
            perfil = Perfil(user_id=user_id)
        perfil.save(using=database)


class Migration(migrations.Migration):
    dependencies = [
        ('app', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        # Preserva auth.User e permite contas administrativas sem e-mail.
        migrations.RunSQL(
            "CREATE UNIQUE INDEX propp_auth_user_email_uniq "
            "ON auth_user (LOWER(email)) WHERE email <> '';",
            reverse_sql="DROP INDEX propp_auth_user_email_uniq;",
        ),
        migrations.RunPython(preencher_perfis, migrations.RunPython.noop),
    ]
