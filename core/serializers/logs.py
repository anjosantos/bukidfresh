from rest_framework import serializers
from core.models import logs
from hashid_field.rest import HashidSerializerCharField
from marketplace.models import customers


class FilterLogSerializer(serializers.ListSerializer):
    def to_representation(self, data):
        request = self.context.get('request')
        if request:
            data = data.filter(buyer__user__pk=request.user.pk)
        return super(FilterLogSerializer, self).to_representation(
            data
        )


class LogSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='core.Log.id', read_only=True
    )
    buyer = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Customer.id'
        ),
        queryset=customers.Customer.objects.all()
    )

    class Meta:
        model = logs.Log
        fields = '__all__'
        list_serializer_class = FilterLogSerializer
