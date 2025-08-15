from django.forms import ModelForm

from ..models import Location


class LocationForm(ModelForm):
    class Meta:
        model = Location
        fields = ['hlbnumber', 'street', 'sitio', 'barangay',
                  'citymun', 'province', 'region', 'zipcode',
                  'latitude', 'longitude', 'zone']
