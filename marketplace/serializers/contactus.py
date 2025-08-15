from rest_framework import serializers
from ..models import orders
from marketplace.models import contactus
from hashid_field.rest import HashidSerializerCharField


class ContactUsSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.ContactUs.id', read_only=True
    )

    class Meta:
        model = contactus.ContactUs
        fields = '__all__'
