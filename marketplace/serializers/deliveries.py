from rest_framework import serializers
from marketplace.models import deliveries
from hashid_field.rest import HashidSerializerCharField
from core.serializers import PaymentOptionSerializer


class DeliverySerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Delivery.id', read_only=True
    )
    payment_options = PaymentOptionSerializer(many=True)

    class Meta:
        model = deliveries.Delivery
        fields = '__all__'
