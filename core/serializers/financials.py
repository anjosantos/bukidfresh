from rest_framework import serializers
from ..models import financials

from hashid_field.rest import HashidSerializerCharField


class PaymentOptionSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='core.PaymentOption.id', read_only=True
    )

    class Meta:
        model = financials.PaymentOption
        fields = '__all__'
