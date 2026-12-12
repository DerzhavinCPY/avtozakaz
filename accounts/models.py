from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from .managers import UserManager
from .validators import cyrillic_name, login_characters, phone_format


class User(AbstractBaseUser, PermissionsMixin):
    username = models.TextField(
        "логин", unique=True,
        validators=[MinLengthValidator(6), login_characters],
    )
    full_name = models.TextField("ФИО", validators=[cyrillic_name])
    phone = models.CharField("телефон", max_length=15, validators=[phone_format])
    email = models.EmailField("электронная почта")
    is_staff = models.BooleanField("администратор", default=False)
    is_active = models.BooleanField("учётная запись активна", default=True)
    date_joined = models.DateTimeField("дата регистрации", default=timezone.now)

    objects = UserManager()
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["full_name", "phone", "email"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
        ordering = ["username"]
        constraints = [
            models.UniqueConstraint(Lower("username"), name="accounts_username_ci_unique"),
        ]

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else self.username

    def __str__(self):
        return f"{self.full_name} ({self.username})"
