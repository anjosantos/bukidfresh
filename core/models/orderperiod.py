from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


class OrderPeriod(models.Model):
    """
    The start and end dates (Delivery date).
    """
    ST_DRAFT = 10
    ST_ACTIVE = 20
    ST_INACTIVE = 30
    STATUSES = (
        (ST_DRAFT, "Draft"),
        (ST_ACTIVE, "Active"),
        (ST_INACTIVE, "Inactive")
    )

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    delivery_date = models.DateTimeField()
    status = models.PositiveSmallIntegerField(
        "Status",
        choices=STATUSES,
        default=ST_DRAFT
    )

    class Meta:
        verbose_name = 'OrderPeriod'
        verbose_name_plural = 'OrderPeriods'
        unique_together = ['delivery_date']
        ordering = ['-delivery_date']

    def __str__(self):
        formatedDate = self.delivery_date.strftime("%B %d, %Y")
        # return 'Cycle - ( {} )'.format(formatedDate)
        return formatedDate

    def latest_active(self, obj):
        return obj.objects.last('end_date')

    def save(self, *args, **kwargs):
        from marketplace.models.cart import CartItem
        if self.id is None:
            CartItem.objects.all().delete()

        super(OrderPeriod, self).save(*args, **kwargs)
