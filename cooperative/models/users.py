from django.db import models

from .base import Cooperative
from core.models import UserDetailsMixin, TimeStampMixin,\
                    Address, CustomUser


class CooperativeAssignee(UserDetailsMixin, CustomUser):
    cooperative = models.OneToOneField(Cooperative, on_delete=models.CASCADE)
    utype = models.PositiveIntegerField(default=UserDetailsMixin.COOP_ASSIGNEE)


class CooperativeFarmer(UserDetailsMixin, TimeStampMixin,
                        Address, CustomUser):
    DISCLAIMER = "Setting this to No means your \
                 cooperative assignee has access \
                 to your eMagsasaka account."

    cooperative = models.ForeignKey(Cooperative, on_delete=models.CASCADE)
    utype = models.PositiveIntegerField(default=UserDetailsMixin.COOP_FARMER)
    portal_access = models.BooleanField('Access to Login?', default=True,
                                        help_text=DISCLAIMER)

    def __str__(self):
        return '{}, {}'.format(self.last_name, self.first_name)
