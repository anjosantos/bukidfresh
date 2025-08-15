from rest_framework import serializers
from ..models import orders
from marketplace.models import cart, customers
from inventory.models import products
from hashid_field.rest import HashidSerializerCharField
from django.core.exceptions import ObjectDoesNotExist


class FilterCartSerializer(serializers.ListSerializer):
    def to_representation(self, data):
        request = self.context.get('request')
        data = data.filter(customer__pk=request.user.customer.pk)
        return super(FilterCartSerializer, self).to_representation(
            data
        )


class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='inventory.Product.id'
        ),
        queryset=products.Product.objects.all()
    )
    id = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    cart = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Cart.id'
        ),
        queryset=cart.Cart.objects.all()
    )
    base_weight = serializers.SerializerMethodField()
    base_weight_text = serializers.SerializerMethodField()
    is_available = serializers.SerializerMethodField()
    is_soldout = serializers.SerializerMethodField()
    bayong_allocation = serializers.SerializerMethodField()
    qty_type = serializers.SerializerMethodField()
    current_stock = serializers.SerializerMethodField()
    is_cash_coupon = serializers.SerializerMethodField()

    class Meta:
        model = cart.CartItem
        fields = (
            'id', 'product', 'name', 'image', 'price', 'description',
            'quantity', 'cart', 'base_weight_text', 'base_weight',
            'is_available', 'bayong_allocation', 'qty_type', 'is_soldout',
            'current_stock', 'is_cash_coupon'
        )

    def get_id(self, obj):
        return str(obj.product.id)

    def get_name(self, obj):
        return obj.product.name

    def get_image(self, obj):
        if obj.product.images.first():
            return self.context['request'].build_absolute_uri(
                obj.product.images.first().image.url
            )
        return self.context['request'].build_absolute_uri(
            '/images/no-image.png'
        )

    def get_price(self, obj):
        return obj.product.prices.last().sell_price

    def get_description(self, obj):
        return obj.product.description

    def create(self, validated_data):
        request = self.context.get('request')
        cart_id = validated_data.get('cart', None)
        try:
            existing_cart = cart.Cart.objects.get(
                customer=request.user.customer.id, pk=cart_id.id
            )
        except ObjectDoesNotExist:
            raise serializers.ValidationError(
                'No Cart'
            )
        if not existing_cart:
            raise serializers.ValidationError(
                'Privileges Error'
            )

        product = validated_data.get('product', None)
        cart_items = cart.CartItem.objects.filter(
            product=product, cart=cart_id
        )
        if cart_items:
            cart_items.delete()

        quantity = validated_data.get('quantity', None)
        if quantity == 0:
            raise serializers.ValidationError(
                'Zero Quantity'
            )

        cart_item = cart.CartItem.objects.create(**validated_data)
        return cart_item

    def get_base_weight(self, obj):
        return obj.product.base_weight

    def get_base_weight_text(self, obj):
        return obj.product.get_base_weight()

    def get_is_available(self, obj):
        return obj.product.get_is_live_available()

    def get_is_soldout(self, obj):
        if (obj.product.get_is_live_soldout()):
            return "true"
        return "false"

    def get_bayong_allocation(self, obj):
        return obj.product.get_bayong_allocation()

    def get_qty_type(self, obj):
        return obj.product.qty_type

    def get_current_stock(self, obj):
        if (obj.product.stock == 0):
            return -1
        return obj.product.get_current_stock()

    def get_is_cash_coupon(self, obj):
        return obj.product.is_cash_coupon


class CartSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Cart.id', read_only=True
    )
    customer = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Customer.id'
        ),
        queryset=customers.Customer.objects.all()
    )
    cartitems = CartItemSerializer(many=True)

    class Meta:
        model = cart.Cart
        fields = '__all__'
        list_serializer_class = FilterCartSerializer
