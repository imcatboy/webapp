import redis

from typing import List, Optional
from logging import getLogger
from django.db.models.signals import post_save
from django.dispatch import receiver

from django.conf import settings
from core.models.users import Order
from core.schemas import OrderUpdateSchema


logger = getLogger(__name__)
r = redis.from_url(settings.REDIS_URL)


@receiver(post_save, sender=Order)
def order_status_changed(instance: Order, created: bool, update_fields: Optional[List[str]] = None, **kwargs):
    if created:
        return
    if update_fields and 'status' not in update_fields:
        return

    logger.info(f"Order status changed: {instance.id} - {instance.status}")
    payload = OrderUpdateSchema(
        order_id=instance.id,
        user_telegram_id=instance.user.telegram_id,
        new_status=instance.status,
    ).model_dump_json()
    
    r.publish('order_updates', payload)