from datetime import datetime

from django import forms
from django.utils import timezone

from .models import Booking


class BookingForm(forms.Form):
    start_date = forms.DateField(
        label="Дата начала аренды", widget=forms.DateInput(attrs={"type": "date"}),
    )
    start_time = forms.TimeField(
        label="Время начала аренды", help_text="Часовой пояс Europe/Samara (UTC+4).",
        widget=forms.TimeInput(attrs={"type": "time"}),
    )
    delivery_method = forms.ChoiceField(
        label="Способ получения", choices=Booking.DeliveryMethod.choices,
    )
    delivery_address = forms.CharField(
        label="Адрес доставки", required=False,
        help_text="Заполните при выборе доставки по адресу.",
        widget=forms.Textarea(attrs={"rows": 3, "autocomplete": "street-address"}),
    )
    payment_method = forms.ChoiceField(
        label="Способ оплаты",
        choices=[("", "Выберите способ оплаты"), *Booking.PaymentMethod.choices],
    )

    def __init__(self, *args, car, **kwargs):
        self.car = car
        super().__init__(*args, **kwargs)
        self.fields["start_date"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean(self):
        data = super().clean()
        start_date, start_time = data.get("start_date"), data.get("start_time")
        if start_date and start_time:
            start = timezone.make_aware(
                datetime.combine(start_date, start_time), timezone.get_default_timezone(),
            )
            if start <= timezone.now():
                self.add_error("start_time", "Начало аренды должно быть позже текущего момента.")
            else:
                data["rental_start"] = start
        method = data.get("delivery_method")
        if method == Booking.DeliveryMethod.DELIVERY:
            if not self.car.supports_delivery:
                self.add_error("delivery_method", "Для этого автомобиля доставка недоступна.")
            if not data.get("delivery_address"):
                self.add_error("delivery_address", "Укажите адрес доставки.")
        elif method == Booking.DeliveryMethod.PICKUP:
            if not self.car.supports_pickup:
                self.add_error("delivery_method", "Для этого автомобиля самовывоз недоступен.")
            data["delivery_address"] = ""
        return data


class StatusForm(forms.Form):
    status = forms.ChoiceField(label="Статус", choices=Booking.Status.choices)


class AdminFilterForm(forms.Form):
    status = forms.ChoiceField(
        label="Статус заявки", required=False,
        choices=[("", "Все статусы"), *Booking.Status.choices],
    )
