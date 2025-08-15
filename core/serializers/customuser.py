from rest_framework import serializers
from ..models import customuser

from hashid_field.rest import HashidSerializerCharField
from rest_auth.registration.serializers import RegisterSerializer

from marketplace.models import Customer


class CustomUserSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='core.CustomUser.id', read_only=True
    )
    mobile = serializers.SerializerMethodField()

    class Meta:
        model = customuser.CustomUser
        fields = (
            'id', 'email', 'username', 'first_name', 'last_name', 'mobile'
        )
        extra_kwargs = {'username': {'required': False}, 'first_name': {'required': True}}

    def update(self, instance, validated_data):
        request = self.context.get('request')
        if request.user.pk != instance.pk:
            raise serializers.ValidationError(
                'Privileges Error'
            )

        customer = Customer.objects.filter(user=instance).first()
        customer.mobile = request.data.get('mobile', '')
        customer.save()
        return super().update(instance, validated_data)

    def get_mobile(self, obj):
        if getattr(obj, 'customer', False):
            return str(obj.customer.mobile)
        return None


class CustomUserRegisterSerializer(RegisterSerializer):
    first_name = serializers.CharField(
        required=True,
        max_length=30
    )
    last_name = serializers.CharField(
        required=True,
        max_length=150
    )

    def get_cleaned_data(self):
        data_dict = super().get_cleaned_data()
        data_dict['first_name'] = self.validated_data.get('first_name', '')
        data_dict['last_name'] = self.validated_data.get('last_name', '')
        return data_dict


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
