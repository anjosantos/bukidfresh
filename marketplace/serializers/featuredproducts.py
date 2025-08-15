from rest_framework import serializers
from ..models import featuredproducts
from inventory.serializers import ProductSerializer
from hashid_field.rest import HashidSerializerCharField


class FeaturedProductsSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.FeaturedProduct.id', read_only=True
    )
    product = ProductSerializer()

    class Meta:
        model = featuredproducts.FeaturedProduct
        fields = '__all__'
