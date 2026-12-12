import unicodedata

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

login_characters = RegexValidator(
    r"\A[A-Za-z0-9]+\Z",
    "Используйте только латинские буквы и цифры.",
)
phone_format = RegexValidator(
    r"\A8\([0-9]{3}\)[0-9]{3}-[0-9]{2}-[0-9]{2}\Z",
    "Укажите телефон в формате 8(XXX)XXX-XX-XX.",
)


def cyrillic_name(value):
    letters = [char for char in value if char != " "]
    if not letters or any(
        not char.isalpha()
        or not unicodedata.name(char, "").startswith("CYRILLIC")
        for char in letters
    ):
        raise ValidationError("ФИО должно содержать только кириллицу и пробелы.")
