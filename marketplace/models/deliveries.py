from django.db import models
from django.conf import settings

from hashid_field import HashidAutoField
from core.models import TimeStampMixin, PaymentOption


class Delivery(TimeStampMixin, models.Model):
    id = HashidAutoField('Delivery Id',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)
    name = models.CharField(max_length=100, blank=True)
    description = models.CharField(max_length=255, blank=True)
    payment_options = models.ManyToManyField(PaymentOption)
    created_at = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        return self.name
