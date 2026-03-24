from django.db.models import ObjectDoesNotExist
from ninja import NinjaAPI

from core.exceptions import NotEnoughStockError
from django_admin.api import api_router


exception_router = NinjaAPI()
exception_router.add_router("", api_router)


@exception_router.exception_handler(NotEnoughStockError)
def on_not_enough_stock_error(request, exc):
    return exception_router.create_response(
        request, {"error": "Not enough stock", "details": str(exc)}, status=400
    )


@exception_router.exception_handler(ObjectDoesNotExist)
def on_does_not_exist(request, exc):
    return exception_router.create_response(request, {"error": "Object not found"}, status=404)


@exception_router.exception_handler(Exception)
def on_any_error(request, exc):
    return exception_router.create_response(
        request, {"error": "Something went wrong on the server"}, status=500
    )