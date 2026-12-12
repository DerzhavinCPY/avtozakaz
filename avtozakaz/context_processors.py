from django.conf import settings


def portal(request):
    return {
        "portal_name": "АвтоЗаказ",
        "pickup_address": settings.PICKUP_ADDRESS,
        "delivery_fee": settings.DELIVERY_FEE,
    }
