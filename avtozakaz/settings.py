import os
from decimal import Decimal
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent
RUNTIME_DIR = (BASE_DIR / "runtime").resolve()
if not RUNTIME_DIR.is_relative_to(BASE_DIR):
    raise ImproperlyConfigured("Каталог runtime должен находиться внутри проекта.")
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)

SECRET_KEY = os.environ.get("AVTOZAKAZ_SECRET_KEY")
if not SECRET_KEY:
    secret_path = RUNTIME_DIR / "secret.key"
    try:
        with secret_path.open("x", encoding="ascii") as stream:
            stream.write(get_random_secret_key())
    except FileExistsError:
        pass
    SECRET_KEY = secret_path.read_text(encoding="ascii").strip()

DEBUG = os.environ.get("AVTOZAKAZ_DEBUG", "0") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "[::1]", "testserver"]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "fleet",
    "orders",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "avtozakaz.urls"
WSGI_APPLICATION = "avtozakaz.wsgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "avtozakaz.context_processors.portal",
    ]},
}]

database_name = Path(os.environ.get("AVTOZAKAZ_DATABASE", str(RUNTIME_DIR / "db.sqlite3")))
if not database_name.is_absolute():
    database_name = BASE_DIR / database_name
database_name = database_name.resolve()
if not database_name.is_relative_to(BASE_DIR):
    raise ImproperlyConfigured("Файл базы данных должен находиться внутри проекта.")
database_name.parent.mkdir(parents=True, exist_ok=True)
DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": database_name,
    "OPTIONS": {"timeout": 20},
}}

AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [{
    "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    "OPTIONS": {"min_length": 8},
}]
LANGUAGE_CODE = "ru"
TIME_ZONE = "Europe/Samara"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [
    BASE_DIR / "static",
    ("fleet", BASE_DIR / "visualizations" / "fleet"),
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "fleet:catalog"
LOGOUT_REDIRECT_URL = "accounts:login"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True

PICKUP_ADDRESS = "г. Ижевск, ул. Ленина, 112"
DELIVERY_FEE = Decimal("1500.00")

CSRF_FAILURE_VIEW = "avtozakaz.views.csrf_failure"

COOKIE_PREFIX = os.environ.get("AVTOZAKAZ_COOKIE_PREFIX", "avtozakaz")
SESSION_COOKIE_NAME = COOKIE_PREFIX + "_session"
CSRF_COOKIE_NAME = COOKIE_PREFIX + "_csrf"
