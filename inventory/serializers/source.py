from rest_framework import serializers
from inventory.models import source
from hashid_field.rest import HashidSerializerCharField


class SourceSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='inventory.Source.id', read_only=True
    )

    class Meta:
        model = source.Source
        fields = ('id', 'name', 'description')
