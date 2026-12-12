from django.urls import include, path

from .views import static_asset

urlpatterns = [
    path("accounts/", include("accounts.urls")),
    path("orders/", include("orders.urls")),
    path("static/<path:path>", static_asset),
    path("", include("fleet.urls")),
]
