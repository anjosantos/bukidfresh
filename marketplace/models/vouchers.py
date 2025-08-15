from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField

from core.models import TimeStampMixin, PaymentOption
from marketplace.models.pickuppoints import PickupPoint


class Voucher(TimeStampMixin, models.Model):
    ST_ACTIVE = 10
    ST_INACTIVE = 20
    STATUSES = (
        (ST_ACTIVE, "Active"),
        (ST_INACTIVE, "Inactive"),
    )
    ST_AMOUNT = 10
    ST_PERCENTAGE = 20
    DISCOUNT_TYPES = (
        (ST_AMOUNT, "Amount"),
        (ST_PERCENTAGE, "Percentage"),
    )
    id = HashidAutoField('Voucher Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    code = models.CharField('Code', max_length=15)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    status = models.PositiveSmallIntegerField(
        "Status", choices=STATUSES, default=ST_INACTIVE
    )
    allowed_usage_per_user = models.IntegerField(
        'Allowed Usage per User', default=1
    )
    discount_type = models.PositiveSmallIntegerField(
        "Discount Type", choices=DISCOUNT_TYPES, default=ST_AMOUNT
    )
    discount_amount = models.DecimalField(
        'Discount Amount', default=0, decimal_places=2, max_digits=7
    )
    pickuppoint = models.ForeignKey(
        PickupPoint, models.SET_NULL, null=True, related_name='vouchers',
        blank=True
    )
    payment_option = models.ForeignKey(
        PaymentOption, models.SET_NULL, null=True, related_name='vouchers',
        blank=True
    )
    min_amount = models.DecimalField(
        'Minimum Amount', default=0, decimal_places=2, max_digits=7
    )
    max_usage = models.IntegerField(
        'Maximum Usage', blank=True, default=0
    )
