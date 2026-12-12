from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q


class Booking(models.Model):
    class DeliveryMethod(models.TextChoices):
        PICKUP = "pickup", "Самовывоз из пункта выдачи"
        DELIVERY = "delivery", "Доставка по адресу"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Наличными при получении"
        CARD = "card", "Картой при получении"

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        CONFIRMED = "confirmed", "Подтверждена"
        REJECTED = "rejected", "Отклонена"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name="bookings", verbose_name="клиент",
    )
    car = models.ForeignKey(
        "fleet.Car", on_delete=models.PROTECT,
        related_name="bookings", verbose_name="автомобиль",
    )
    rental_start = models.DateTimeField("начало аренды")
    delivery_method = models.CharField(
        "способ получения", max_length=8, choices=DeliveryMethod.choices,
    )
    delivery_address = models.TextField("адрес доставки", blank=True)
    delivery_fee = models.DecimalField(
        "стоимость доставки", max_digits=10, decimal_places=2, default=Decimal("0.00"),
    )
    payment_method = models.CharField(
        "способ оплаты", max_length=4, choices=PaymentMethod.choices,
    )
    status = models.CharField(
        "статус", max_length=9, choices=Status.choices, default=Status.NEW,
    )
    created_at = models.DateTimeField("создана", auto_now_add=True)
    updated_at = models.DateTimeField("изменена", auto_now=True)

    class Meta:
        verbose_name = "заявка"
        verbose_name_plural = "заявки"
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(delivery_method__in=["pickup", "delivery"]),
                name="orders_valid_delivery_method",
            ),
            models.CheckConstraint(
                condition=Q(payment_method__in=["cash", "card"]),
                name="orders_valid_payment_method",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["new", "confirmed", "rejected"]),
                name="orders_valid_status",
            ),
            models.CheckConstraint(condition=Q(delivery_fee__gte=0), name="orders_nonnegative_delivery_fee"),
        ]

    def __str__(self):
        return f"Заявка {self.pk}: {self.car}"
