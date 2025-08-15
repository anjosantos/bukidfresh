from django.db import models
from django.conf import settings

from hashid_field import HashidAutoField
from core.models import TimeStampMixin
from inventory.models import Product


class ProductCategory(TimeStampMixin, models.Model):
    id = HashidAutoField('Product Category Id',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)
    code = models.CharField(max_length=100, blank=True)
    name = models.CharField(max_length=100, blank=True)
    description = models.CharField(max_length=255, blank=True)
    products = models.ManyToManyField(Product, related_name='category')

    class Meta:
        verbose_name_plural = 'Product Categories'

    def __str__(self):
        return self.name
