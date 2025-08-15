from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField
from phone_field import PhoneField

from core.models import CustomUser, UserDetailsMixin, TimeStampMixin,\
                    Address
from inventory.models import Product


class CustomerManager(models.Manager):
    def get_queryset(self):
        return super(
            CustomerManager, self
        ).get_queryset().select_related('user')


class Customer(UserDetailsMixin, TimeStampMixin):
    id = HashidAutoField('Customer Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    utype = models.PositiveIntegerField(default=UserDetailsMixin.CUSTOMER)
    bayong_onhand = models.PositiveIntegerField(default=0)
    bayong_credit = models.PositiveIntegerField(default=0)
    objects = CustomerManager()

    def __str__(self):
        return '{} {}'.format(self.user.first_name, self.user.last_name)

    class Meta:
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'

    @property
    def name(self):
        return f'{self.user.first_name} {self.user.last_name}'

    @property
    def email(self):
        return self.user.email

    @property
    def number(self):
        return self.mobile


class CustomerAddress(Address, TimeStampMixin, models.Model):
    ST_ACTIVE = 10
    ST_DELETED = 20
    STATUSES = (
        (ST_ACTIVE, "Active"),
        (ST_DELETED, "Deleted"),
    )
    id = HashidAutoField('Customer Address Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    customer = models.ForeignKey(
        Customer, related_name='addresses', on_delete=models.CASCADE
    )
    name = models.CharField('Name', max_length=255)
    mobile = PhoneField('Mobile Number')
    status = models.PositiveSmallIntegerField("Status",
                                              choices=STATUSES,
                                              default=ST_ACTIVE)
