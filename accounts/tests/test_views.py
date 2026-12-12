from django.conf import settings
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from accounts.models import User


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AccountFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="Client01", password="12345678", full_name="Иванов Иван",
            phone="8(999)123-45-67", email="client@example.com",
        )

    def data(self, **changes):
        values = {
            "username": "NewUser01", "password": "12345678", "full_name": "Петров Пётр",
            "phone": "8(999)123-45-67", "email": "new@example.com",
        }
        values.update(changes)
        return values

    def test_registration_has_exactly_five_required_business_fields(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(list(response.context["form"].fields), [
            "username", "password", "full_name", "phone", "email",
        ])
        self.assertTrue(all(field.required for field in response.context["form"].fields.values()))
        self.assertContains(response, "Создать пользователя")

    def test_valid_registration_does_not_log_in_automatically(self):
        response = self.client.post(reverse("accounts:register"), self.data(username="ABCDEF", full_name="Ёж"))
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(username="ABCDEF")
        self.assertTrue(user.check_password("12345678"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_each_registration_field_is_required(self):
        count = User.objects.count()
        for field in self.data():
            values = self.data()
            values[field] = ""
            with self.subTest(field=field):
                response = self.client.post(reverse("accounts:register"), values)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].has_error(field))
                self.assertEqual(User.objects.count(), count)

    def test_invalid_registration_values_do_not_create_user(self):
        cases = [
            ("username", "abcde"), ("username", "Клиент01"),
            ("username", "client_01"), ("username", " client01"),
            ("password", "1234567"), ("full_name", "John Smith"),
            ("full_name", "Иван-Пётр"), ("phone", "89991234567"),
            ("phone", "+7(999)123-45-67"), ("email", "wrong-address"),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                before = User.objects.count()
                response = self.client.post(reverse("accounts:register"), self.data(**{field: value}))
                self.assertTrue(response.context["form"].has_error(field))
                self.assertEqual(User.objects.count(), before)

    def test_case_variant_login_is_taken(self):
        response = self.client.post(reverse("accounts:register"), self.data(username="CLIENT01"))
        self.assertContains(response, "Этот логин уже занят.")
        self.assertEqual(User.objects.count(), 1)

    def test_client_cannot_assign_admin_rights_during_registration(self):
        response = self.client.post(reverse("accounts:register"), self.data(is_staff="on", is_superuser="on"))
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="NewUser01")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_password_spaces_are_preserved(self):
        self.client.post(reverse("accounts:register"), self.data(password=" 123456 "))
        response = self.client.post(reverse("accounts:login"), {
            "username": "NewUser01", "password": " 123456 ",
        })
        self.assertRedirects(response, reverse("fleet:catalog"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), User.objects.get(username="NewUser01").pk)

    def test_login_is_case_insensitive(self):
        response = self.client.post(reverse("accounts:login"), {
            "username": "cLiEnT01", "password": "12345678",
        })
        self.assertRedirects(response, reverse("fleet:catalog"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_wrong_credentials_show_message_without_login(self):
        for values in [
            {"username": "Client01", "password": "wrongpass"},
            {"username": "Nobody01", "password": "12345678"},
        ]:
            with self.subTest(values=values):
                response = self.client.post(reverse("accounts:login"), values)
                self.assertContains(response, "Неверный логин или пароль.")
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_empty_login_fields_show_errors(self):
        response = self.client.post(reverse("accounts:login"), {})
        self.assertTrue(response.context["form"].has_error("username"))
        self.assertTrue(response.context["form"].has_error("password"))

    def test_both_registration_login_links_exist(self):
        login = self.client.get(reverse("accounts:login"))
        register = self.client.get(reverse("accounts:register"))
        self.assertContains(login, "Ещё не зарегистрированы? Регистрация")
        self.assertContains(login, 'href="' + reverse("accounts:register") + '"')
        self.assertContains(register, 'href="' + reverse("accounts:login") + '"')

    def test_logout_requires_post_and_clears_session(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_registration_is_csrf_protected(self):
        browser = Client(enforce_csrf_checks=True)
        browser.get(reverse("accounts:register"))
        response = browser.post(reverse("accounts:register"), self.data())
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Не удалось проверить отправку", status_code=403)
        token = browser.cookies[settings.CSRF_COOKIE_NAME].value
        response = browser.post(reverse("accounts:register"), self.data(csrfmiddlewaretoken=token))
        self.assertEqual(response.status_code, 302)
