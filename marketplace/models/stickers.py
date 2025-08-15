from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField

from core.models import TimeStampMixin
from marketplace.models.customers import Customer
from marketplace.models.orders import Order


class Sticker(TimeStampMixin, models.Model):
    ST_ACTIVE = 10
    ST_REDEEMED = 20
    STATUSES = (
        (ST_ACTIVE, "Active"),
        (ST_REDEEMED, "Redeemed"),
    )
    id = HashidAutoField('Sticker Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    status = models.PositiveSmallIntegerField(
        "Status", choices=STATUSES, default=ST_ACTIVE
    )
    customer = models.ForeignKey(
        Customer, related_name='stickers', on_delete=models.CASCADE
    )
    order = models.ForeignKey(
        Order, related_name='stickers', on_delete=models.CASCADE
    )
    remarks = models.TextField(max_length=355, blank=True)
