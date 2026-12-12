from django import forms

from fleet.models import Car
from orders.models import Booking


class CatalogFilterForm(forms.Form):
    vehicle_class = forms.ChoiceField(
        label="Класс", required=False,
        choices=[("", "Любой класс"), *Car.VehicleClass.choices],
    )
    body_type = forms.ChoiceField(
        label="Тип кузова", required=False,
        choices=[("", "Любой кузов"), *Car.BodyType.choices],
    )
    delivery_method = forms.ChoiceField(
        label="Способ получения", required=False,
        choices=[("", "Любой способ"), *Booking.DeliveryMethod.choices],
    )
