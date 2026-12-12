from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("new/<slug:slug>/", views.create, name="create"),
    path("admin/", views.admin_list, name="admin_list"),
    path("admin/<int:pk>/status/", views.update_status, name="update_status"),
]
