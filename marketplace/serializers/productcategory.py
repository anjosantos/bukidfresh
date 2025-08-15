from rest_framework import serializers
from marketplace.models import productcategory
from hashid_field.rest import HashidSerializerCharField


class ProductCategorySerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.ProductCategory.id', read_only=True
    )

    class Meta:
        model = productcategory.ProductCategory
        fields = ('id', 'code', 'name')
