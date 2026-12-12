from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect("fleet:catalog")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error("username", "Этот логин уже занят.")
        except ValidationError:
            form.add_error(None, "Не удалось создать учётную запись. Проверьте введённые данные.")
        else:
            messages.success(request, "Учётная запись создана. Войдите с вашим логином и паролем.")
            return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form})


def login(request):
    if request.user.is_authenticated:
        return redirect("fleet:catalog")
    form = LoginForm(request, request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.user)
        return redirect("fleet:catalog")
    return render(request, "accounts/login.html", {"form": form})


@login_required
@require_POST
def logout(request):
    auth_logout(request)
    messages.success(request, "Вы вышли из учётной записи.")
    return redirect("accounts:login")
