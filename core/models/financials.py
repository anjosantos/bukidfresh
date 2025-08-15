from django.db import models
from django.conf import settings

from hashid_field import HashidAutoField


class BankAccount(models.Model):
    BDO = 1
    BPI = 2
    BPIF = 3
    LAND = 4
    UNION = 5
    METRO = 6
    SEC = 7
    RURAL = 8
    OTHER = 9
    BANK_CHOICES = (
        (BDO, 'BDO Unibank'),
        (BPI, 'BPI Savings'),
        (BPIF, 'BPI Family Bank'),
        (LAND, 'LandBank'),
        (UNION, 'Union Bank'),
        (METRO, 'Metrobank'),
        (SEC, 'Security Bank'),
        (RURAL, 'Rural Bank'),
        (OTHER, 'Other'),
    )

    TYPE_CHOICES = (
        (1, 'Savings Account'),
        (2, 'Current Account'),
        (3, 'Checking Account'),
        (4, 'Other'),
    )

    bank_name = models.PositiveSmallIntegerField(choices=BANK_CHOICES)
    account_name = models.CharField('Registered Account Name',
                                    max_length=150, blank=True,
                                    help_text='Leave blank if the same as the\
                                        registered name.')
    account_num = models.CharField('Account Number',
                                   max_length=20)
    account_type = models.PositiveSmallIntegerField(choices=TYPE_CHOICES)

    def __str__(self):
        bank = dict(BankAccount.BANK_CHOICES)[self.bank_name]
        acct_type = dict(BankAccount.TYPE_CHOICES)[self.account_type]
        return '{} ({} - {})'.format(self.account_name, bank, acct_type)


class PaymentOption(models.Model):
    id = HashidAutoField('Payment Option Id',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)
    code = models.CharField(max_length=3)
    name = models.CharField(max_length=30)
    instruction = models.CharField(max_length=255)
    
    def __str__(self):
        return self.name
