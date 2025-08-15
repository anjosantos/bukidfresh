from django.db import models
from django.conf import settings

from hashid_field import HashidAutoField
from core.models import TimeStampMixin
from inventory.models import Product


class FeaturedProduct(TimeStampMixin, models.Model):
    ST_DRAFT = 10
    ST_ACTIVE = 20
    ST_INACTIVE = 30
    STATUSES = (
        (ST_DRAFT, "Draft"),
        (ST_ACTIVE, "Active"),
        (ST_INACTIVE, "Inactive")
    )
    id = HashidAutoField('Featured Product Id',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)
    priority = models.PositiveSmallIntegerField(
        "Priority",
        default=0
    )
    status = models.PositiveSmallIntegerField(
        "Status",
        choices=STATUSES,
        default=ST_DRAFT
    )
    product = models.ForeignKey(
        Product, related_name='featuredproducts', on_delete=models.CASCADE
    )
