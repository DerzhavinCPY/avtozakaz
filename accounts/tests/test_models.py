from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings

from accounts.models import User


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class UserIntegrityTests(TestCase):
    def data(self, **changes):
        values = {
            "username": "Client01", "password": "12345678",
            "full_name": "Иванов Иван", "phone": "8(999)123-45-67",
            "email": "client@example.com",
        }
        values.update(changes)
        return values

    def test_database_rejects_case_variant_without_model_validation(self):
        user = User.objects.create_user(**self.data())
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create(
                    username="CLIENT01", password=user.password,
                    full_name="Петров Пётр", phone="8(999)123-45-67",
                    email="other@example.com",
                )

    def test_same_phone_and_email_are_not_unique(self):
        User.objects.create_user(**self.data())
        other = User.objects.create_user(**self.data(username="Client02"))
        self.assertIsNotNone(other.pk)

    def test_six_letters_and_eight_digits_password_are_accepted(self):
        user = User.objects.create_user(**self.data(username="ABCDEF", full_name="Ёж"))
        self.assertTrue(user.check_password("12345678"))

    def test_short_password_is_rejected(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user(**self.data(password="1234567"))

    def test_login_alphabet_and_minimum(self):
        for username in ["abcde", "Клиент01", "client_01", "client 01", "Ｃｌｉｅｎｔ"]:
            with self.subTest(username=username), self.assertRaises(ValidationError):
                User.objects.create_user(**self.data(username=username))

    def test_full_name_alphabet(self):
        for name in ["John Smith", "Иван-Пётр", "   "]:
            with self.subTest(name=name), self.assertRaises(ValidationError):
                User.objects.create_user(**self.data(full_name=name))
