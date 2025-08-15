from rest_framework import serializers
from ..models import products
from core.models import OrderPeriod
from inventory.serializers.source import SourceSerializer

from django.utils import timezone


class ProductPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = products.ProductPrice
        fields = '__all__'


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = products.ProductImage
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()
    base_weight_text = serializers.SerializerMethodField()
    sources = SourceSerializer(many=True)
    product_categories = serializers.SerializerMethodField()
    is_available = serializers.SerializerMethodField()
    is_soldout = serializers.SerializerMethodField()
    bayong_allocation = serializers.SerializerMethodField()
    current_stock = serializers.SerializerMethodField()

    class Meta:
        model = products.Product
        fields = (
            'id', 'name', 'image', 'price', 'description',
            'status', 'base_weight', 'base_weight_text', 'qty_type',
            'sources', 'is_available', 'product_categories',
            'bayong_allocation', 'is_soldout', 'recipe', 'recipe_link',
            'current_stock', 'is_cash_coupon'
        )

    def get_id(self, obj):
        return str(obj.id)

    def get_image(self, obj):
        if obj.images.first():
            return self.context['request'].build_absolute_uri(
                obj.images.first().image.url
            )
        return self.context['request'].build_absolute_uri(
            '/images/no-image.png'
        )

    def get_price(self, obj):
        today = timezone.localtime()
        if obj.prices.all() and obj.prices.filter(
            order_period__status=20,
            order_period__start_date__lte=today,
            order_period__end_date__gte=today
        ):
            return obj.prices.filter(
                order_period__status=20,
                order_period__start_date__lte=today,
                order_period__end_date__gte=today
            ).latest(
                'created'
            ).sell_price
        elif obj.prices.all():
            return obj.prices.filter(
                sell_price__isnull=False
            ).latest(
                'order_period__delivery_date'
            ).sell_price
        return "---"

    def get_base_weight_text(self, obj):
        return obj.get_base_weight()

    def get_is_available(self, obj):
        return obj.get_is_live_available()

    def get_is_soldout(self, obj):
        if (obj.get_is_live_soldout()):
            return "true"
        return "false"

    def get_product_categories(self, obj):
        from marketplace.serializers import ProductCategorySerializer
        return ProductCategorySerializer(
            obj.category, many=True
        ).data

    def get_bayong_allocation(self, obj):
        return obj.get_bayong_allocation()

    def get_current_stock(self, obj):
        if (obj.stock == 0):
            return -1
        return obj.get_current_stock()
