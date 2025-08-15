from django.db import models
from django.urls import reverse
from django.conf import settings

from django.utils import timezone
from hashid_field import HashidAutoField
from versatileimagefield.fields import VersatileImageField

from django.dispatch import receiver
from django.db.models.signals import post_delete
from django.db.models import Sum

from core.models import TimeStampMixin, OrderPeriod
from core.utils import get_weight_text

from inventory.utils import optimize_image
from .sets import ProductSet


class Product(TimeStampMixin, models.Model):
    FM_CON = 0
    FM_GAP = 1
    FM_ORG = 2
    FM_CHOICES = (
        (FM_CON, 'Conventional'),
        (FM_GAP, 'Good Agricultural Practices'),
        (FM_ORG, 'Organic')
    )
    ST_INACTIVE = 10
    ST_ACTIVE = 20
    ST_DELETED = 30
    STATUSES = (
        (ST_INACTIVE, "Inactive"),
        (ST_ACTIVE, "Active"),
        (ST_DELETED, "Deleted"),
    )
    QT_INDIVIDUAL = 'individual'
    QT_PACK = 'pack'
    QUANTITY_TYPE = (
        (QT_INDIVIDUAL, "Individual"),
        (QT_PACK, "Pack"),
    )
    PR_SI = 'single'
    PR_ST = 'set'
    PRODUCT_TYPE = (
        (PR_SI, "Single"),
        (PR_ST, "Set"),
    )
    id = HashidAutoField('Product Code',
                         primary_key=True,
                         min_length=4,
                         alphabet=settings.DEFAULT_PROD_ALPHA,
                         allow_int_lookup=True)
    name = models.CharField(max_length=100)

    variety = models.CharField(max_length=100, blank=True)
    description = models.TextField(max_length=1000)
    prd_type = models.CharField(
        "Product Type",
        max_length=20,
        choices=PRODUCT_TYPE,
        default=PR_SI
    )

    prd_set = models.ForeignKey(
        ProductSet, related_name='set', on_delete=models.CASCADE,
        null=True, blank=True
    )

    farm_method = models.SmallIntegerField('Farming Method',
                                           choices=FM_CHOICES,
                                           default=FM_CON)
    base_weight = models.IntegerField('Base Weight (g)')
    qty_type = models.CharField(
        "Quantity Type",
        max_length=20,
        choices=QUANTITY_TYPE,
        default=QT_INDIVIDUAL
    )
    qty_approx = models.CharField(max_length=255, default=1)
    bayong_base_alloc = models.DecimalField(
        'Bayong Allocation', decimal_places=2, max_digits=7, null=True
    )
    status = models.PositiveSmallIntegerField(
        "Status",
        choices=STATUSES,
        default=ST_INACTIVE
    )
    quality = models.BooleanField('Good Quality',
                                  help_text='Yes: Good; No: Semi',
                                  default=True)
    stock = models.PositiveIntegerField(default=0)
    recipe = models.TextField(max_length=1000, null=True, blank=True)
    recipe_link = models.CharField(max_length=255, null=True, blank=True)
    is_cash_coupon = models.BooleanField(
        'Is Cash Coupon - No shipping, no order minimum', default=False
    )

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        unique_together = ['name', 'farm_method', ]
        ordering = ['status', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("product_detail", kwargs={"pk": self.pk})

    def get_base_weight(self):
        return get_weight_text(self.base_weight)

    def get_is_live_soldout(self):
        from marketplace.models import OrderLine
        current_order_period = OrderPeriod.objects.filter(status=20).order_by('-delivery_date').first()
        total_orders = False
        if current_order_period:
            total_orders = OrderLine.objects.filter(
                order__order_period__pk=current_order_period.pk,
                product__pk=self.pk
            ).aggregate(Sum('quantity'))
        total_orders_qty = 0
        if total_orders and total_orders['quantity__sum']:
            total_orders_qty = total_orders['quantity__sum']
        if total_orders and (self.stock == 0 or (
            self.stock > 0 and self.stock > total_orders_qty
        )):
            return False
        return True

    def get_is_live_available(self):
        today = timezone.localtime()
        if self.prices.all() and self.prices.filter(
            order_period__status=20,
            order_period__start_date__lte=today,
            order_period__end_date__gte=today
        ) and not self.get_is_live_soldout():
            return "true"
        return "false"

    def get_current_stock(self):
        from marketplace.models import OrderLine
        current_order_period = OrderPeriod.objects.filter(status=20).order_by('-delivery_date').first()
        total_orders = False
        if current_order_period:
            total_orders = OrderLine.objects.filter(
                order__order_period__pk=current_order_period.pk,
                product__pk=self.pk
            ).aggregate(Sum('quantity'))
        total_orders_qty = 0
        if total_orders and total_orders['quantity__sum']:
            total_orders_qty = total_orders['quantity__sum']
        if total_orders and total_orders_qty > 0:
            return self.stock - total_orders_qty
        return self.stock

    def get_bayong_allocation(self):
        today = timezone.localtime()
        if self.prices.all() and self.prices.filter(
            order_period__status=20,
            order_period__start_date__lte=today,
            order_period__end_date__gte=today
        ):
            return self.prices.filter(
                order_period__status=20,
                order_period__start_date__lte=today,
                order_period__end_date__gte=today
            ).latest(
                'created'
            ).bayong_alloc
        return self.bayong_base_alloc


class ProductPrice(TimeStampMixin, models.Model):
    order_period = models.ForeignKey(OrderPeriod, on_delete=models.CASCADE)
    product = models.ForeignKey(
        Product, related_name='prices', on_delete=models.CASCADE
    )
    sell_price = models.DecimalField('Selling Price per Pack',
                                     decimal_places=2, max_digits=7)
    buy_price = models.DecimalField('Farm Buy Price',
                                    decimal_places=2, max_digits=7)
    bayong_alloc = models.DecimalField('Bayong allocation',
                                       decimal_places=2, max_digits=7,
                                       default=0)

    class Meta:
        verbose_name = 'Price'
        verbose_name_plural = 'Prices'
        unique_together = ['order_period', 'product']

    def __str__(self):
        return '{}'.format(self.product)

    def get_absolute_url(self):
        return reverse('price_detail', kwargs={"pk": self.pk})

    @property
    def base_weight(self):
        return 'per {} gms'.format(self.product.base_weight)

    @property
    def base_weight_orig(self):
        return self.product.base_weight

    def save(self, *args, **kwargs):
        if self.bayong_alloc == 0:
            self.bayong_alloc = self.product.bayong_base_alloc

        super(ProductPrice, self).save(*args, **kwargs)


class ProductImage(TimeStampMixin, models.Model):
    product = models.ForeignKey(
        Product, related_name='images', on_delete=models.CASCADE
    )
    title = models.CharField(max_length=255, blank=True)
    modified_at = models.DateTimeField(auto_now=True, editable=False)
    image = VersatileImageField(
        upload_to='img/products',
        max_length=255
    )

    class Meta:
        verbose_name = 'Images'
        verbose_name_plural = 'Images'

    def __str__(self):
        return f'{self.product}: {self.image}'

    def save(self, *args, **kwargs):
        if self.image:
            self.image = optimize_image(
                self.image, settings.PRODUCT_MAX_IMAGE_WIDTH
            )
        super(ProductImage, self).save(*args, **kwargs)


class ProductSetItem(TimeStampMixin, models.Model):
    set_id = models.ForeignKey(ProductSet, on_delete=models.CASCADE)
    product = models.ForeignKey(
        Product, related_name='setitem', on_delete=models.CASCADE,
        limit_choices_to={'prd_type': 'single'}
    )
    quantity = models.IntegerField('Quantity')

    @property
    def is_active(self):
        if self.product.status == 20:
            return "Active"
        else:
            return "Inactive"

    class Meta:
        verbose_name = 'Set item'
        verbose_name_plural = 'Set items'
        unique_together = ['set_id', 'product']


@receiver(post_delete, sender=ProductImage)
def image_post_delete(sender, instance, **kwargs):
    instance.image.delete_sized_images()
    instance.image.delete(save=False)
