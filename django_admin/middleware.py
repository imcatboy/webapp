import json
import hmac
import hashlib

from asgiref.sync import iscoroutinefunction, markcoroutinefunction
from django.http import JsonResponse, HttpRequest, HttpResponse
from typing import Callable, Awaitable
from urllib.parse import parse_qsl
from django.conf import settings
from typing import Optional

from core.models import TelegramUser
from core.services import get_user


class TelegramAuthMiddleware:
    async_capable = True
    sync_capable = False

    def __init__(self, get_response: Callable[[HttpRequest], Awaitable[HttpResponse]]):
        self.get_response = get_response

        if iscoroutinefunction(self.get_response):
            markcoroutinefunction(self)

    async def __call__(self, request):
        if not request.path.startswith("/api/"):
            return await self.get_response(request)

        init_data = request.headers.get("X-Telegram-Init-Data")

        if not init_data:
            return JsonResponse({"error": "Init data required"}, status=401)

        data_dict = self.validate_init_data(init_data)

        if not data_dict or "user" not in data_dict:
            return JsonResponse({"error": "Invalid init data"}, status=401)

        try:
            tg_user_data = json.loads(data_dict["user"])
            telegram_id = int(tg_user_data.get("id"))
            request.user = await get_user(telegram_id)
        except (json.JSONDecodeError, KeyError, ValueError):
            print("Invalid user data format")
            return JsonResponse({"error": "Invalid user data format"}, status=401)
        except TelegramUser.DoesNotExist:
            print("User not found")
            return JsonResponse({"error": "User not found"}, status=404)

        return await self.get_response(request)

    def validate_init_data(self, init_data: str) -> Optional[dict]:
        try:
            values = dict(parse_qsl(init_data))
            received_hash = values.pop("hash")

            data_check_string = "\n".join(
                f"{key}={value}" for key, value in sorted(values.items())
            )

            secret_key = hmac.new(
                b"WebAppData", settings.TELEGRAM_BOT_TOKEN.encode(), hashlib.sha256
            ).digest()

            computed_hash = hmac.new(
                secret_key, data_check_string.encode(), hashlib.sha256
            ).hexdigest()

            return values if computed_hash == received_hash else None
        except Exception:
            return None
