from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.conf import settings
from hashid_field import HashidAutoField
import random


# User ORM
class CustomUserManager(UserManager):
    """
    User Manager to easily search for a group of users. For future use.
    """
    pass


# Custom User model
class CustomUser(AbstractUser):
    """
    User class with custom ID and other related fields.
    """
    id = HashidAutoField('User Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_USER_ALPHA,
                         allow_int_lookup=True)
    birth = models.DateField('Date of Birth',
                             null=True)
    temp_pass = models.CharField('Temporary Password',
                                 max_length=10,
                                 null=True)
    receiving_email = models.BooleanField(
        default=True,
        help_text='If set to False, the user should never recieve an email from us'
    )

    objects = CustomUserManager()

    def __str__(self):
        return self.username

    def clean(self):
        if not self.username:
            from re import sub
            last_name = sub(r'\s', '', self.last_name)
            base_username = (self.first_name[:2] + last_name).lower()
            if CustomUser.objects.filter(username=base_username).count():
                base_username = '{}{:03d}'.format(base_username,
                                                  random.randrange(1, 999))
            self.username = base_username
        if not self.password:
            random_pass = CustomUser.objects.make_random_password()
            self.temp_pass = random_pass
            self.set_password(random_pass)
