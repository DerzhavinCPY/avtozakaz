from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from fleet.models import Car


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CatalogFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="Client01", password="12345678", full_name="Иванов Иван",
            phone="8(999)123-45-67", email="client@example.com",
        )
        cls.sedan = Car.objects.create(
            name="Седан", slug="sedan", vehicle_class="economy", body_type="sedan",
            supports_delivery=False,
        )
        cls.minivan = Car.objects.create(
            name="Минивэн", slug="minivan", vehicle_class="business", body_type="minivan",
            supports_pickup=False,
        )

    def test_catalog_requires_login(self):
        response = self.client.get(reverse("fleet:catalog"))
        self.assertRedirects(response, reverse("accounts:login") + "?next=/")

    def test_catalog_filters_by_class_body_and_receipt(self):
        self.client.force_login(self.user)
        for params, expected in [
            ({"vehicle_class": "economy"}, [self.sedan.pk]),
            ({"body_type": "minivan"}, [self.minivan.pk]),
            ({"delivery_method": "pickup"}, [self.sedan.pk]),
            ({"delivery_method": "delivery"}, [self.minivan.pk]),
            ({"vehicle_class": "economy", "body_type": "minivan"}, []),
        ]:
            with self.subTest(params=params):
                response = self.client.get(reverse("fleet:catalog"), params)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(list(response.context["cars"].values_list("pk", flat=True)), expected)

    def test_invalid_filter_shows_error(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("fleet:catalog"), {"vehicle_class": "premium"})
        self.assertTrue(response.context["filter_form"].has_error("vehicle_class"))
        self.assertFalse(response.context["cars"].exists())

    def test_delivery_choice_is_passed_to_booking(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("fleet:catalog"), {"delivery_method": "delivery"})
        self.assertContains(response, reverse("orders:create", args=[self.minivan.slug]) + "?delivery_method=delivery")

    def test_public_photo_is_served_on_windows(self):
        response = self.client.get("/static/fleet/lada-granta.png")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/png")
        response.close()

    def test_static_path_cannot_read_runtime(self):
        response = self.client.get("/static/../runtime/secret.key")
        self.assertIn(response.status_code, [400, 404])
        response.close()

    def test_unknown_page_has_no_debug_details(self):
        response = self.client.get("/missing-page/")
        self.assertContains(response, "Страница не найдена", status_code=404)
        self.assertNotIn(b"Traceback", response.content)
