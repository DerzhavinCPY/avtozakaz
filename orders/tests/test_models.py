from datetime import timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase, override_settings
from django.utils import timezone

from accounts.models import User
from fleet.models import Car
from orders.models import Booking


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class BookingIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(
            username="Client01", password="12345678", full_name="Иванов Иван",
            phone="8(999)123-45-67", email="client@example.com",
        )
        cls.car = Car.objects.create(
            name="Автомобиль", slug="car", vehicle_class="economy", body_type="sedan",
        )

    def data(self, **changes):
        values = {
            "customer": self.customer, "car": self.car,
            "rental_start": timezone.now() + timedelta(days=1),
            "delivery_method": "pickup", "payment_method": "cash",
            "delivery_fee": Decimal("0.00"),
        }
        values.update(changes)
        return values

    def test_car_and_customer_with_booking_are_protected(self):
        Booking.objects.create(**self.data())
        with self.assertRaises(ProtectedError):
            self.car.delete()
        with self.assertRaises(ProtectedError):
            self.customer.delete()

    def test_unlisted_status_cannot_be_saved_directly(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Booking.objects.create(**self.data(status="unknown"))

    def test_negative_delivery_fee_cannot_be_saved(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Booking.objects.create(**self.data(delivery_fee=Decimal("-1.00")))
