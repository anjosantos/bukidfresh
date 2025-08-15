from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField
from phone_field import PhoneField

from core.models import TimeStampMixin


class ContactUs(TimeStampMixin, models.Model):
    ST_OPEN = 10
    ST_DONE = 20
    STATUSES = (
        (ST_OPEN, "Open"),
        (ST_DONE, "Done")
    )
    PURPOSES = (
        ('pickup_partner', "Be a Pickup Partner"),
        ('wholesale_buying', "Wholesale Buying"),
        ('farmer', "Become a Partner Farmer"),
        ('others', "Others"),
    )
    id = HashidAutoField('Contact Us Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    name = models.CharField(max_length=255)
    number = PhoneField('Mobile Number', blank=True)
    email_address = models.EmailField(blank=True)
    purpose = models.CharField("Purpose",
                               max_length=50,
                               choices=PURPOSES,
                               default='others')
    message = models.CharField(max_length=255)
    status = models.PositiveSmallIntegerField("Status",
                                              choices=STATUSES,
                                              default=ST_OPEN)

    class Meta:
        verbose_name_plural = 'ContactUs'

    def __str__(self):
        return '{}, {}'.format(self.name, self.email_address)
