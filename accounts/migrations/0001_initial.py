import accounts.managers
import accounts.validators
import django.core.validators
import django.db.models.functions.text
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('username', models.TextField(unique=True, validators=[django.core.validators.MinLengthValidator(6), django.core.validators.RegexValidator('\\A[A-Za-z0-9]+\\Z', 'Используйте только латинские буквы и цифры.')], verbose_name='логин')),
                ('full_name', models.TextField(validators=[accounts.validators.cyrillic_name], verbose_name='ФИО')),
                ('phone', models.CharField(max_length=15, validators=[django.core.validators.RegexValidator('\\A8\\([0-9]{3}\\)[0-9]{3}-[0-9]{2}-[0-9]{2}\\Z', 'Укажите телефон в формате 8(XXX)XXX-XX-XX.')], verbose_name='телефон')),
                ('email', models.EmailField(max_length=254, verbose_name='электронная почта')),
                ('is_staff', models.BooleanField(default=False, verbose_name='администратор')),
                ('is_active', models.BooleanField(default=True, verbose_name='учётная запись активна')),
                ('date_joined', models.DateTimeField(default=django.utils.timezone.now, verbose_name='дата регистрации')),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'пользователь',
                'verbose_name_plural': 'пользователи',
                'ordering': ['username'],
                'constraints': [models.UniqueConstraint(django.db.models.functions.text.Lower('username'), name='accounts_username_ci_unique')],
            },
            managers=[
                ('objects', accounts.managers.UserManager()),
            ],
        ),
    ]
