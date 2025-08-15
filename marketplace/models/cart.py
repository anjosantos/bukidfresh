from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField

from core.models import TimeStampMixin
from marketplace.models import Customer
from inventory.models import Product


class Cart(TimeStampMixin, models.Model):
    id = HashidAutoField('Cart Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    customer = models.OneToOneField(
        Customer, related_name='cart', on_delete=models.CASCADE
    )
    
    @property
    def mobile(self):
        return self.customer.mobile

    @property
    def email(self):
        return self.customer.user.email

    class Meta:
        verbose_name = 'Cart'
        verbose_name_plural = 'Cart'


class CartItem(TimeStampMixin, models.Model):
    cart = models.ForeignKey(
        Cart, related_name='cartitems', on_delete=models.CASCADE
    )
    product = models.ForeignKey(
        Product, related_name='cartitems', on_delete=models.CASCADE
    )
    quantity = models.IntegerField('Quantity of Packs')
