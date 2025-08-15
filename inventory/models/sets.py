from django.db import models
from django.conf import settings

from hashid_field import HashidAutoField
from core.models import TimeStampMixin
# from inventory.models import Product


class ProductSet(TimeStampMixin, models.Model):

    id = HashidAutoField('Set Id',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)

    name = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Set'
        verbose_name_plural = 'Sets'
        unique_together = ['name']

    def __str__(self):
        return self.name
