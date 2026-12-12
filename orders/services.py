from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Booking


class BookingService:
    @staticmethod
    @transaction.atomic
    def create(*, customer, car, rental_start, delivery_method, payment_method, delivery_address=""):
        if timezone.is_naive(rental_start) or rental_start <= timezone.now():
            raise ValidationError("Начало аренды должно быть позже текущего момента.")
        if delivery_method == Booking.DeliveryMethod.DELIVERY:
            if not car.supports_delivery:
                raise ValidationError("Для этого автомобиля доставка недоступна.")
            address = delivery_address.strip()
            if not address:
                raise ValidationError("Укажите адрес доставки.")
            fee = settings.DELIVERY_FEE
        else:
            if not car.supports_pickup:
                raise ValidationError("Для этого автомобиля самовывоз недоступен.")
            address, fee = "", Decimal("0.00")
        booking = Booking(
            customer=customer, car=car, rental_start=rental_start,
            delivery_method=delivery_method, delivery_address=address,
            delivery_fee=fee, payment_method=payment_method,
        )
        booking.full_clean()
        booking.save()
        return booking
