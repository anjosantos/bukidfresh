from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField

from core.models import TimeStampMixin
from marketplace.models import Customer


class Log(TimeStampMixin, models.Model):
    TYPE_INFO = 10
    TYPE_WARNING = 20
    TYPE_ERROR = 30
    TYPES = (
        (TYPE_INFO, "Info"),
        (TYPE_WARNING, "Warning"),
        (TYPE_ERROR, "Error")
    )
    id = HashidAutoField('Log Id',
                         primary_key=True,
                         min_length=12,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    log_type = models.PositiveSmallIntegerField(
        "Type", choices=TYPES, default=TYPE_INFO
    )
    buyer = models.ForeignKey(
        Customer, related_name='logs', on_delete=models.CASCADE,
        null=True, blank=True
    )
    trigger = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=5, blank=True)
    headers = models.TextField(max_length=500, blank=True)
    data = models.TextField(max_length=500, blank=True)
    details = models.TextField(max_length=500, blank=True)
