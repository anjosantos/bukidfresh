from rest_framework import serializers
from ..models import orderperiod

from hashid_field.rest import HashidSerializerCharField


class OrderPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = orderperiod.OrderPeriod
        fields = '__all__'
