from rest_framework import serializers
from ..models import vouchers

from hashid_field.rest import HashidSerializerCharField

from marketplace.serializers.pickuppoints import PickupPointSerializer
from core.serializers.financials import PaymentOptionSerializer


class VoucherSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Voucher.id', read_only=True
    )
    pickuppoint = PickupPointSerializer()
    payment_option = PaymentOptionSerializer()

    class Meta:
        model = vouchers.Voucher
        fields = '__all__'
