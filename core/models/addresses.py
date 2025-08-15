from django.db import models


# Address mixins
class Address(models.Model):
    """
    A static address to be linked to an entity. This can be inherited
    by other models.
    """
    hlbnumber = models.CharField('House/Block/Lot Number', max_length=100)
    street = models.CharField('Street Address', max_length=100, blank=True)
    sitio = models.CharField('Sitio or Purok', max_length=100, blank=True)
    barangay = models.CharField(max_length=100)
    citymun = models.CharField('City/Municipality', max_length=100)
    province = models.CharField(max_length=100)
    region = models.CharField(max_length=100, blank=True)
    zipcode = models.CharField(max_length=6, blank=True)

    class Meta:
        abstract = True

    def __str__(self):
        return f'{self.hlbnumber}, {self.street}, {self.sitio}, {self.barangay}, {self.citymun}, {self.province}, {self.region}, {self.zipcode}'


class LocationTypeMixin(models.Model):
    """
    Mixin class to determine the type of location.
    """
    PICKUP_POINT = 1
    WAREHOUSE = 2
    DELIVERY_POINT = 3
    FARM = 4
    LTYPE_CHOICES = (
        (PICKUP_POINT, 'Cooperative Pick-Up Point'),
        (WAREHOUSE, 'eMagsasaka Warehouse'),
        (DELIVERY_POINT, 'Buyer Delivery Point'),
        (FARM, 'Farm Location'),
    )

    ltype = models.PositiveIntegerField('Location Type',
                                        choices=LTYPE_CHOICES,
                                        null=True)

    class Meta:
        abstract = True


# Base Zone model
class Zone(models.Model):
    """
    A designated Zone number for each location
    """
    name = models.CharField('Descriptive Name', max_length=100)

    def __str__(self):
        return self.name


# Base Location model
class Location(Address):
    """
    A static address to be linked to an entity. This can be inherited
    by other models.
    """
    latitude = models.DecimalField(max_digits=9,
                                   decimal_places=6,
                                   null=True)
    longitude = models.DecimalField(max_digits=9,
                                    decimal_places=6,
                                    null=True)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL,
                             null=True)

    def __str__(self):
        return '{}, {} ({} - [{}, {}])'.format(
            self.citymun, self.province,
            self.zone, self.latitude, self.longitude
        )

    @property
    def coordinates(self):
        return '({}, {})'.format(
            self.latitude, self.longitude
        )
