from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from fleet.models import Car

from .forms import AdminFilterForm, BookingForm, StatusForm
from .models import Booking
from .permissions import staff_required
from .services import BookingService


@login_required
def create(request, slug):
    car = get_object_or_404(Car, slug=slug)
    default_method = "pickup" if car.supports_pickup else "delivery"
    selected_method = request.GET.get("delivery_method", default_method)
    if selected_method not in Booking.DeliveryMethod.values:
        selected_method = default_method
    form = BookingForm(
        request.POST if request.method == "POST" else None,
        car=car, initial={"delivery_method": selected_method},
    )
    if request.method == "POST" and form.is_valid():
        values = form.cleaned_data
        try:
            booking = BookingService.create(
                customer=request.user, car=car, rental_start=values["rental_start"],
                delivery_method=values["delivery_method"],
                delivery_address=values.get("delivery_address", ""),
                payment_method=values["payment_method"],
            )
        except ValidationError as error:
            form.add_error(None, error)
        except IntegrityError:
            form.add_error(None, "Не удалось сохранить заявку. Обновите страницу и повторите отправку.")
        else:
            messages.success(request, f"Заявка №{booking.pk} отправлена на рассмотрение.")
            return redirect("fleet:catalog")
    return render(request, "orders/create.html", {"car": car, "form": form})


@staff_required
@require_safe
def admin_list(request):
    filter_form = AdminFilterForm(request.GET or None)
    bookings = Booking.objects.select_related("customer", "car").all()
    selected_status = ""
    if filter_form.is_bound:
        if filter_form.is_valid():
            selected_status = filter_form.cleaned_data["status"]
            if selected_status:
                bookings = bookings.filter(status=selected_status)
        else:
            bookings = bookings.none()
    page = Paginator(bookings, 20).get_page(request.GET.get("page"))
    for booking in page:
        booking.status_form = StatusForm(initial={"status": booking.status})
        booking.status_form.fields["status"].widget.attrs["id"] = f"status-{booking.pk}"
    return render(request, "orders/admin_list.html", {
        "filter_form": filter_form, "page": page, "selected_status": selected_status,
    })


@staff_required
@require_POST
def update_status(request, pk):
    form = StatusForm(request.POST)
    if form.is_valid():
        with transaction.atomic():
            booking = get_object_or_404(Booking.objects.select_for_update(), pk=pk)
            booking.status = form.cleaned_data["status"]
            booking.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Статус заявки №{booking.pk} сохранён.")
    else:
        messages.error(request, "Выберите допустимый статус заявки.")
    return redirect("orders:admin_list")
