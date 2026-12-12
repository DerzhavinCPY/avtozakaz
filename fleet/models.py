from django.db import models
from django.db.models import Q


class Car(models.Model):
    class VehicleClass(models.TextChoices):
        ECONOMY = "economy", "Эконом"
        COMFORT = "comfort", "Комфорт"
        BUSINESS = "business", "Бизнес"

    class BodyType(models.TextChoices):
        SEDAN = "sedan", "Седан"
        HATCHBACK = "hatchback", "Хэтчбек"
        CROSSOVER = "crossover", "Кроссовер"
        MINIVAN = "minivan", "Минивэн"

    name = models.CharField("автомобиль", max_length=160)
    slug = models.SlugField("адрес карточки", unique=True)
    vehicle_class = models.CharField("класс", max_length=8, choices=VehicleClass.choices)
    body_type = models.CharField("кузов", max_length=9, choices=BodyType.choices)
    photo_path = models.CharField("фотография", max_length=255, blank=True)
    photo_author = models.CharField("автор фотографии", max_length=255, blank=True)
    photo_source_url = models.URLField("источник фотографии", blank=True)
    photo_license = models.CharField("лицензия фотографии", max_length=100, blank=True)
    photo_license_url = models.URLField("ссылка на лицензию", blank=True)
    supports_pickup = models.BooleanField("самовывоз", default=True)
    supports_delivery = models.BooleanField("доставка", default=True)

    class Meta:
        verbose_name = "автомобиль"
        verbose_name_plural = "автомобили"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                condition=Q(vehicle_class__in=["economy", "comfort", "business"]),
                name="fleet_valid_vehicle_class",
            ),
            models.CheckConstraint(
                condition=Q(body_type__in=["sedan", "hatchback", "crossover", "minivan"]),
                name="fleet_valid_body_type",
            ),
        ]

    def __str__(self):
        return self.name
