from rest_framework import serializers
from ..models import orders
from marketplace.models import pickuppoints
from hashid_field.rest import HashidSerializerCharField


class PickupPointSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.PickupPoint.id', read_only=True
    )

    class Meta:
        model = pickuppoints.PickupPoint
        fields = '__all__'
