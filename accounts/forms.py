from django import forms
from django.contrib.auth import authenticate

from .models import User
from .validators import cyrillic_name, login_characters, phone_format


class RegistrationForm(forms.Form):
    username = forms.CharField(
        label="Логин", min_length=6, strip=False, validators=[login_characters],
        help_text="Не менее 6 символов: латинские буквы и цифры.",
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}),
    )
    password = forms.CharField(
        label="Пароль", min_length=8, strip=False, help_text="Не менее 8 символов.",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    full_name = forms.CharField(
        label="ФИО", validators=[cyrillic_name], help_text="Кириллица и пробелы.",
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    phone = forms.CharField(
        label="Телефон", strip=False, validators=[phone_format],
        widget=forms.TextInput(attrs={
            "autocomplete": "tel-national", "inputmode": "tel",
            "placeholder": "8(999)123-45-67", "maxlength": "15",
        }),
    )
    email = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "name@example.com"}),
    )

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Этот логин уже занят.")
        return username

    def save(self):
        return User.objects.create_user(**self.cleaned_data)


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Логин", strip=False,
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}),
    )
    password = forms.CharField(
        label="Пароль", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def __init__(self, request, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        data = super().clean()
        if data.get("username") and data.get("password"):
            self.user = authenticate(
                self.request, username=data["username"], password=data["password"],
            )
            if self.user is None:
                raise forms.ValidationError("Неверный логин или пароль.")
        return data
