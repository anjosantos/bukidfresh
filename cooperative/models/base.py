from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField

from core.models import Address, Location, LocationTypeMixin,\
                    BankAccount, TimeStampMixin, PhoneAndFaxMixin


class CooperativeType(models.Model):
    """
    Designates the type of Cooperative. A Cooperative can
    have more than one type
    """
    AR = 1
    AG = 2
    CBK = 3
    CSR = 4
    CRD = 5
    MKT = 6
    MPC = 7
    PR = 8
    COOP_TYPE_CHOICES = (
        (AR, 'Agrarian Reform'),
        (AG, 'Agriculture'),
        (CBK, 'Cooperative Bank'),
        (CSR, 'Consumer'),
        (CRD, 'Credit'),
        (MKT, 'Marketing'),
        (MPC, 'Multi-Purpose'),
        (PR, 'Producer'),
    )
    name = models.PositiveSmallIntegerField(unique=True,
                                            choices=COOP_TYPE_CHOICES)

    def __str__(self):
        return self.name

    class Meta:
        abstract = True


class Cooperative(TimeStampMixin, PhoneAndFaxMixin, Address):
    """
    The entity representing a group of farmers.
    """
    id = HashidAutoField(primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA)
    name = models.CharField('Registered Name',
                            max_length=200,
                            unique=True)
    short_name = models.CharField('Short Name/Acronym',
                                  max_length=25,
                                  blank=True)
    members = models.PositiveSmallIntegerField()
    date_inc = models.DateField('Date of Incorporation')
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        unique_together = ('name', 'date_inc',)


class PickupLocation(LocationTypeMixin, Location):
    """
    A designated pick-up location for the goods.
    """
    cooperative = models.OneToOneField(Cooperative,
                                       on_delete=models.CASCADE)
    ltype = models.PositiveSmallIntegerField(
                    default=LocationTypeMixin.PICKUP_POINT)

    def __str__(self):
        return '{} ({} [{},{}])'.format(self.cooperative.name, self.zone,
                                        self.citymun, self.province)


class CoopBankAccount(BankAccount):
    """
    A designated bank account to remit sales
    """
    cooperative = models.OneToOneField(Cooperative,
                                       on_delete=models.CASCADE)
