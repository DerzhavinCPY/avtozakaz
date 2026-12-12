from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .forms import CatalogFilterForm
from .models import Car


@login_required
@require_safe
def catalog(request):
    form = CatalogFilterForm(request.GET or None)
    cars = Car.objects.all()
    selected_delivery_method = ""
    if form.is_bound:
        if form.is_valid():
            values = form.cleaned_data
            if values["vehicle_class"]:
                cars = cars.filter(vehicle_class=values["vehicle_class"])
            if values["body_type"]:
                cars = cars.filter(body_type=values["body_type"])
            selected_delivery_method = values["delivery_method"]
            if selected_delivery_method == "pickup":
                cars = cars.filter(supports_pickup=True)
            elif selected_delivery_method == "delivery":
                cars = cars.filter(supports_delivery=True)
        else:
            cars = cars.none()
    return render(request, "fleet/catalog.html", {
        "filter_form": form, "cars": cars,
        "selected_delivery_method": selected_delivery_method,
    })
