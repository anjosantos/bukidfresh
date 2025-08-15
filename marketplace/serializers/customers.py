from rest_framework import serializers
from ..models import orders
from marketplace.models import customers
from hashid_field.rest import HashidSerializerCharField

from constance import config


class FilterActiveAddressSerializer(serializers.ListSerializer):
    def to_representation(self, data):
        request = self.context.get('request')
        if request:
            data = data.filter(status=10, customer__user__pk=request.user.pk)
        else:
            data = data.filter(status=10)
        return super(FilterActiveAddressSerializer, self).to_representation(
            data
        )


class CustomerAddressSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.CustomerAddress.id', read_only=True
    )
    customer = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Customer.id'
        ),
        queryset=customers.Customer.objects.all()
    )

    class Meta:
        model = customers.CustomerAddress
        fields = '__all__'
        list_serializer_class = FilterActiveAddressSerializer

    def create(self, validated_data):
        request = self.context.get('request')
        customer = validated_data.get('customer', None)
        if request.user.customer.pk != customer.pk:
            raise serializers.ValidationError(
                'Privileges Error'
            )
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get('request')
        if request.user.pk != instance.customer.user.pk:
            raise serializers.ValidationError(
                'Privileges Error'
            )
        return super().update(instance, validated_data)


class CustomerSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Customer.id', read_only=True
    )
    user = serializers.SerializerMethodField()
    username = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    first_name = serializers.SerializerMethodField()
    last_name = serializers.SerializerMethodField()
    is_superuser = serializers.SerializerMethodField()
    cart_id = serializers.SerializerMethodField()
    addresses = CustomerAddressSerializer(many=True)
    stickers = serializers.SerializerMethodField()

    class Meta:
        model = customers.Customer
        fields = (
            'id', 'user', 'username', 'email', 'first_name',
            'last_name', 'is_superuser', 'cart_id', 'mobile', 'addresses',
            'bayong_onhand', 'bayong_credit', 'stickers'
        )

    def get_user(self, obj):
        return str(obj.user.pk)

    def get_username(self, obj):
        return obj.user.username

    def get_email(self, obj):
        return obj.user.email

    def get_first_name(self, obj):
        return obj.user.first_name

    def get_last_name(self, obj):
        return obj.user.last_name

    def get_is_superuser(self, obj):
        return obj.user.is_superuser

    def get_cart_id(self, obj):
        if hasattr(obj, 'cart'):
            return str(obj.cart.id)
        return None

    def get_stickers(self, obj):
        sticker_count = obj.stickers.filter(status=10).count()
        return sticker_count


class ContactUsSerializer(serializers.ModelSerializer):
    class Meta:
        model = customers.Customer
        fields = (
            'id', 'user', 'username', 'email', 'first_name',
            'last_name', 'is_superuser', 'addresses'
        )
