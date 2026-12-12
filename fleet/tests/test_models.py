from django.db import IntegrityError, transaction
from django.test import TestCase

from fleet.models import Car


class CarIntegrityTests(TestCase):
    def test_unlisted_class_cannot_be_saved_directly(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Car.objects.create(
                    name="Автомобиль", slug="car", vehicle_class="premium", body_type="sedan",
                )

    def test_unlisted_body_cannot_be_saved_directly(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Car.objects.create(
                    name="Автомобиль", slug="car", vehicle_class="economy", body_type="wagon",
                )
