from datetime import timedelta
from decimal import Decimal

from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from fleet.models import Car
from orders.models import Booking
from orders.services import BookingService


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class BookingFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(
            username="Client01", password="12345678", full_name="Иванов Иван",
            phone="8(999)123-45-67", email="client@example.com",
        )
        cls.other = User.objects.create_user(
            username="Client02", password="12345678", full_name="Петров Пётр",
            phone="8(999)123-45-67", email="other@example.com",
        )
        cls.admin = User.objects.create_superuser(
            username="Admin01", password="12345678", full_name="Администратор",
            phone="8(999)123-45-67", email="admin@example.com",
        )
        cls.car = Car.objects.create(
            name="Автомобиль", slug="car", vehicle_class="economy", body_type="sedan",
        )
        cls.other_car = Car.objects.create(
            name="Кроссовер", slug="crossover", vehicle_class="comfort", body_type="crossover",
        )

    def setUp(self):
        self.client.force_login(self.customer)

    def data(self, **changes):
        start = timezone.localtime() + timedelta(days=2)
        values = {
            "start_date": start.date().isoformat(), "start_time": "12:30",
            "delivery_method": "pickup", "delivery_address": "", "payment_method": "cash",
        }
        values.update(changes)
        return values

    def booking(self, **changes):
        values = {
            "customer": self.customer, "car": self.car,
            "rental_start": timezone.now() + timedelta(days=2),
            "delivery_method": "pickup", "payment_method": "cash",
        }
        values.update(changes)
        return BookingService.create(**values)

    def test_request_requires_login(self):
        browser = Client()
        response = browser.post(reverse("orders:create", args=[self.car.slug]), self.data())
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Booking.objects.exists())

    def test_pickup_request_is_saved_with_correct_user_and_car(self):
        response = self.client.post(
            reverse("orders:create", args=[self.car.slug]),
            self.data(delivery_address="Лишний адрес", delivery_fee="9999"),
            follow=True,
        )
        self.assertContains(response, "отправлена на рассмотрение")
        booking = Booking.objects.get()
        self.assertEqual(booking.customer, self.customer)
        self.assertEqual(booking.car, self.car)
        self.assertEqual(booking.delivery_address, "")
        self.assertEqual(booking.delivery_fee, Decimal("0.00"))
        self.assertEqual(booking.status, Booking.Status.NEW)

    def test_delivery_fee_user_car_and_status_cannot_be_substituted(self):
        response = self.client.post(
            reverse("orders:create", args=[self.car.slug]),
            self.data(
                delivery_method="delivery", delivery_address="ул. Лесная, 10",
                payment_method="card", delivery_fee="0", customer=self.other.pk,
                car=self.other_car.pk, status="confirmed",
            ),
        )
        self.assertEqual(response.status_code, 302)
        booking = Booking.objects.get()
        self.assertEqual(booking.customer, self.customer)
        self.assertEqual(booking.car, self.car)
        self.assertEqual(booking.delivery_fee, Decimal("1500.00"))
        self.assertEqual(booking.status, Booking.Status.NEW)
        self.assertEqual(booking.delivery_address, "ул. Лесная, 10")

    def test_delivery_address_is_required(self):
        response = self.client.post(
            reverse("orders:create", args=[self.car.slug]),
            self.data(delivery_method="delivery", delivery_address="   "),
        )
        self.assertTrue(response.context["form"].has_error("delivery_address"))
        self.assertFalse(Booking.objects.exists())

    def test_past_date_and_missing_parameters_are_rejected(self):
        cases = [
            {"start_date": (timezone.localdate() - timedelta(days=1)).isoformat()},
            {"start_date": ""}, {"start_time": ""},
            {"delivery_method": "unknown"}, {"payment_method": ""},
            {"payment_method": "online"},
        ]
        for changes in cases:
            with self.subTest(changes=changes):
                response = self.client.post(reverse("orders:create", args=[self.car.slug]), self.data(**changes))
                self.assertTrue(response.context["form"].errors)
                self.assertFalse(Booking.objects.exists())

    def test_local_time_is_preserved_in_samara(self):
        values = self.data()
        self.client.post(reverse("orders:create", args=[self.car.slug]), values)
        booking = Booking.objects.get()
        local = timezone.localtime(booking.rental_start)
        self.assertEqual(local.date().isoformat(), values["start_date"])
        self.assertEqual(local.strftime("%H:%M"), "12:30")
        self.assertEqual(local.utcoffset(), timedelta(hours=4))

    def test_unavailable_delivery_is_rejected(self):
        self.car.supports_delivery = False
        self.car.save(update_fields=["supports_delivery"])
        response = self.client.post(
            reverse("orders:create", args=[self.car.slug]),
            self.data(delivery_method="delivery", delivery_address="ул. Лесная, 10"),
        )
        self.assertTrue(response.context["form"].has_error("delivery_method"))
        self.assertFalse(Booking.objects.exists())

    def test_multiple_requests_are_preserved(self):
        url = reverse("orders:create", args=[self.car.slug])
        self.client.post(url, self.data())
        self.client.post(url, self.data(payment_method="card"))
        self.assertEqual(Booking.objects.filter(customer=self.customer).count(), 2)

    def test_client_cannot_view_or_change_administrative_data(self):
        booking = self.booking()
        self.assertEqual(self.client.get(reverse("orders:admin_list")).status_code, 403)
        response = self.client.post(reverse("orders:update_status", args=[booking.pk]), {"status": "confirmed"})
        self.assertEqual(response.status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, "new")

    def test_administrator_sees_requests_from_all_clients(self):
        self.booking()
        self.booking(customer=self.other, car=self.other_car)
        self.client.force_login(self.admin)
        response = self.client.get(reverse("orders:admin_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page"].paginator.count, 2)
        self.assertContains(response, self.customer.full_name)
        self.assertContains(response, self.other.full_name)

    def test_administrator_can_change_between_all_statuses(self):
        booking = self.booking()
        self.client.force_login(self.admin)
        url = reverse("orders:update_status", args=[booking.pk])
        for original in Booking.Status.values:
            for target in Booking.Status.values:
                with self.subTest(original=original, target=target):
                    booking.status = original
                    booking.save(update_fields=["status"])
                    self.assertRedirects(self.client.post(url, {"status": target}), reverse("orders:admin_list"))
                    booking.refresh_from_db()
                    self.assertEqual(booking.status, target)

    def test_invalid_status_does_not_change_request(self):
        booking = self.booking()
        self.client.force_login(self.admin)
        response = self.client.post(reverse("orders:update_status", args=[booking.pk]), {"status": "paid"}, follow=True)
        self.assertContains(response, "Выберите допустимый статус заявки.")
        booking.refresh_from_db()
        self.assertEqual(booking.status, "new")

    def test_administrative_changes_require_post_and_csrf(self):
        booking = self.booking()
        self.client.force_login(self.admin)
        url = reverse("orders:update_status", args=[booking.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.admin)
        self.assertEqual(browser.post(url, {"status": "confirmed"}).status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, "new")

    def test_delivery_address_is_escaped_in_administrative_page(self):
        self.booking(delivery_method="delivery", delivery_address="<script>alert(1)</script>")
        self.client.force_login(self.admin)
        response = self.client.get(reverse("orders:admin_list"))
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
