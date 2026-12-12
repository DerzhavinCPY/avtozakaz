from django.core.management import call_command
from django.test import TestCase

from fleet.models import Car


class InitialCatalogTests(TestCase):
    def test_seed_covers_required_classes_and_bodies(self):
        call_command("seed_catalog", verbosity=0)
        self.assertEqual(Car.objects.count(), 4)
        self.assertEqual(set(Car.objects.values_list("vehicle_class", flat=True)), set(Car.VehicleClass.values))
        self.assertEqual(set(Car.objects.values_list("body_type", flat=True)), set(Car.BodyType.values))
        self.assertFalse(Car.objects.filter(photo_path="").exists())

    def test_repeat_does_not_duplicate_or_overwrite_existing_record(self):
        call_command("seed_catalog", verbosity=0)
        car = Car.objects.get(slug="lada-granta")
        car.name = "Название владельца"
        car.save(update_fields=["name"])
        call_command("seed_catalog", verbosity=0)
        self.assertEqual(Car.objects.count(), 4)
        car.refresh_from_db()
        self.assertEqual(car.name, "Название владельца")
