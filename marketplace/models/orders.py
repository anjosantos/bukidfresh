from django.db import models
from django.conf import settings
from django.dispatch import receiver
from django.db.models.signals import post_save

from constance import config
from hashid_field import HashidAutoField
from core.models import TimeStampMixin, PaymentOption, OrderPeriod
from decimal import Decimal

from inventory.models.products import Product
from marketplace.models.customers import Customer, CustomerAddress
from marketplace.models.deliveries import Delivery
from marketplace.models.pickuppoints import PickupPoint
from marketplace.models.vouchers import Voucher
from core.utils import get_weight_text

import django.utils.timezone
import math


class Order(TimeStampMixin, models.Model):
    ST_OPEN = 10
    ST_SHIPPED = 20
    ST_DELIVERED = 30
    ST_PAID = 40
    ST_CANCELLED = 50
    STATUSES = (
        (ST_OPEN, "Open"),
        (ST_SHIPPED, "Shipped"),
        (ST_DELIVERED, "Delivered"),
        (ST_PAID, "Paid"),
        (ST_CANCELLED, "Cancelled")
    )
    BUS_HH = 10
    BUS_BU = 20
    BUS_STYLES = (
        (BUS_HH, "Household"),
        (BUS_BU, "Business")
    )

    id = HashidAutoField(
        'Product Code',
        primary_key=True,
        min_length=12,
        alphabet=settings.DEFAULT_PROD_ALPHA,
        allow_int_lookup=True
    )

    order_period = models.ForeignKey(
        OrderPeriod, models.SET_NULL, null=True, related_name='orders',
    )

    buyer = models.ForeignKey(
        Customer, related_name='orders', on_delete=models.CASCADE
    )

    bus_style = models.PositiveSmallIntegerField("Business Style",
                                                 choices=BUS_STYLES,
                                                 default=BUS_HH)

    status = models.PositiveSmallIntegerField("Status",
                                              choices=STATUSES,
                                              default=ST_OPEN)

    priority = models.DecimalField(
        'Priority', null=True, decimal_places=2, max_digits=7,
        blank=True
    )

    payment_option = models.ForeignKey(
        PaymentOption, models.SET_NULL, null=True, related_name='orders',
        blank=True
    )

    delivery = models.ForeignKey(
        Delivery, models.SET_NULL, null=True, related_name='orders',
        blank=True
    )

    pickuppoint = models.ForeignKey(
        PickupPoint, models.SET_NULL, null=True, related_name='orders',
        blank=True
    )

    address = models.ForeignKey(
        CustomerAddress, models.SET_NULL, null=True, related_name='orders',
        blank=True
    )

    remarks = models.TextField(max_length=355, blank=True)

    bayong_to_return = models.PositiveIntegerField(
        'Bayong Return', default=0
    )

    total_bayongs = models.PositiveIntegerField(
        'Bayong Delivery', default=0
    )

    adj_total_bayongs = models.PositiveIntegerField(
        'Bayong Invoice', default=0
    )

    bayong_fee = models.DecimalField(
        'Bayong Fee', default=0, decimal_places=2, max_digits=7
    )

    delivery_fee = models.DecimalField(
        'Delivery Fee', default=0, decimal_places=2, max_digits=7
    )

    discount_price = models.DecimalField(
        'Discount Price', default=0, decimal_places=2, max_digits=7
    )

    created = models.DateTimeField(
        'Created', blank=True, auto_now=True, editable=False
    )

    voucher = models.ForeignKey(
        Voucher, models.SET_NULL, null=True, related_name='orders',
        blank=True
    )

    packer = models.CharField(max_length=255, blank=True)

    email_sent = models.BooleanField(
        'Email sent?', default=False, blank=True
    )

    class Meta:
        ordering = ['-order_period']

    def __str__(self):
        return '{}'.format(self.id)

    def save(self, *args, **kwargs):
        if self.id is None:
            bayong_onhand = self.buyer.bayong_onhand
            bayong_credit = self.buyer.bayong_credit
            if (bayong_credit + self.bayong_to_return) >= self.total_bayongs:
                self.adj_total_bayongs = 0
            else:
                self.adj_total_bayongs = self.total_bayongs - \
                    (bayong_credit + self.bayong_to_return)
            self.buyer.bayong_credit = (
                bayong_credit + self.bayong_to_return -
                (self.total_bayongs - self.adj_total_bayongs)
            )
            self.buyer.bayong_onhand = (
                bayong_onhand + self.total_bayongs - self.bayong_to_return
            )
            self.buyer.save()

            self.delivery_fee = (
                config.DELIVERY_COST if self.delivery.name == "Delivery"
                else config.PICKUP_COST
            )
            # self.created = django.utils.timezone.now
            self.discount_price = 0
        elif int(self.total_bayongs) != self.buyer.bayong_onhand:
            val = self.buyer.bayong_onhand - int(self.total_bayongs)
            self.buyer.bayong_onhand = int(self.total_bayongs)
            self.adj_total_bayongs = self.adj_total_bayongs - val
            if self.adj_total_bayongs < 0:
                self.adj_total_bayongs = 0
            self.buyer.bayong_credit += val
            if self.buyer.bayong_credit < 0:
                self.buyer.bayong_credit = 0
            self.buyer.save()

        if self.voucher and self.voucher.discount_type is 10:
            self.discount_price = self.voucher.discount_amount

        self.bayong_fee = int(self.adj_total_bayongs) * config.BAYONG_COST

        from marketplace.models.stickers import Sticker
        existing_stickers_count = Sticker.objects.filter(order=self).count()
        if self.status is 40 and existing_stickers_count == 0:
            new_stickers_count = math.floor(self.final_subtotal / 1000)
            for x in range(new_stickers_count):
                Sticker.objects.create(order=self, customer=self.buyer)

        super(Order, self).save(*args, **kwargs)

    def count(self):
        return sum(
            order.line_weight
            for order in self.orderlines.all()
        )

    @property
    def initial_subtotal(self):
        return sum(
            orderline.line_total_price for orderline in self.orderlines.all()
        )

    @property
    def final_subtotal(self):
        return sum(
            orderline.fin_total_price for orderline in self.orderlines.filter(
                packed=True
            )
        )

    @property
    def final_total_amount(self):

        if self.orderlines.filter(packed=True).count() > 0:
            return sum(
                orderline.fin_total_price for orderline in self.orderlines.filter(
                    packed=True
                )
            ) + self.bayong_fee + self.delivery_fee - self.discount_price
        else:
            return (self.initial_subtotal + self.bayong_fee +
                    self.delivery_fee - self.discount_price)

    @property
    def bayong_for_delivery(self):
        return self.total_bayongs

    @property
    def bayong_for_invoice(self):
        return self.adj_total_bayongs

    @property
    def firstname(self):
        return self.buyer.user.first_name

    @property
    def lastname(self):
        return self.buyer.user.last_name

    @property
    def mobile(self):
        return self.buyer.mobile

    @property
    def email(self):
        return self.buyer.user.email

    @property
    def hlbnumber(self):
        if self.address:
            return (self.address.hlbnumber)
        return None

    @property
    def barangay(self):
        if self.address:
            return (self.address.barangay)
        return None

    @property
    def city(self):
        if self.address:
            return (self.address.citymun)
        return None

    @property
    def zipcode(self):
        if self.address:
            return (self.address.zipcode)
        return None

    @property
    def inc_items(self):
        return self.orderlines.filter(packed=False).count()


class OrderLine(TimeStampMixin, models.Model):
    order = models.ForeignKey(
        Order, related_name='orderlines', on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product, related_name='orderlines', on_delete=models.CASCADE
    )

    quantity = models.IntegerField('Quantity')

    special_price = models.DecimalField('Special Price per KG',
                                        decimal_places=2, max_digits=7,
                                        default=0, blank=True)

    line_weight = models.DecimalField(
        'Line Weight (g)', null=True, decimal_places=0, max_digits=10,
        blank=True
    )

    line_total_price = models.DecimalField(
        'Initial Total Price', null=True, decimal_places=2,
        max_digits=13
    )

    adj_weight = models.DecimalField(
        'Adjusted Weight (g)', null=True, decimal_places=0, max_digits=10,
        blank=True, default=0
    )

    fin_total_price = models.DecimalField(
        'Final Total Price', null=True, decimal_places=2, max_digits=13,
        blank=True
    )

    packed = models.BooleanField(default=False)

    adj_quantity = models.IntegerField(
        'Adj Quantity', blank=True, default=0
    )

    product_price = models.DecimalField(
        'Product Price', null=True, decimal_places=2, max_digits=7,
        blank=True, default=0
    )

    is_set = models.BooleanField(default=False)

    in_set = models.CharField(max_length=255, blank=True)

    @property
    def prd_type(self):
        return self.product.qty_type

    def __str__(self):
        return ''

    def save(self, *args, **kwargs):
        if self.id is None:
            self.line_weight = self.product.base_weight * self.quantity
            self.adj_weight = self.line_weight
            self.adj_quantity = self.quantity
            self.product_price = self.product.prices.get(
                order_period=self.order.order_period
            ).sell_price

        adj_weight = self.adj_weight if self.adj_weight else 0

        if (self.product_price == 0 or self.product_price is None):
            self.product_price = self.product.prices.get(
                order_period=self.order.order_period
            ).sell_price
            self.line_total_price = (
                    self.product.prices.get(
                        order_period=self.order.order_period
                    ).sell_price * self.quantity
                )
            self.fin_total_price = (
                self.product.prices.get(
                    order_period=self.order.order_period
                ).sell_price / (self.line_weight / Decimal(
                    self.quantity
                ))
            ) * adj_weight
        else:
            self.line_total_price = (
                    self.product_price * self.quantity
                )
            if (self.line_weight != 0):
                self.fin_total_price = (
                    self.product_price / (self.line_weight / Decimal(
                        self.quantity
                    ))
                ) * adj_weight
            else:
                self.fin_total_price = self.product_price * self.quantity

        if not (self.in_set == ''):
            self.fin_total_price = 0
            self.line_total_price = 0

        if self.order.bus_style == 10:
            self.special_price = 0
        else:
            if Decimal(self.special_price) > 0:
                self.fin_total_price = Decimal(
                    self.adj_weight / 1000) * Decimal(self.special_price)
                self.line_total_price = Decimal(
                    self.line_weight / 1000) * Decimal(self.special_price)

        super(OrderLine, self).save(*args, **kwargs)

    def get_line_weight(self):
        return get_weight_text(self.line_weight)

    def get_adj_line_weight(self):
        return get_weight_text(self.adj_weight)

    @property
    def bayong(self):
        return self.product.prices.get(
            order_period=self.order.order_period
        ).bayong_alloc * self.quantity

    @property
    def weight_in_kg(self):
        return self.adj_weight / 1000

    @property
    def price_per_kg(self):
        if (self.product_price == 0 or self.product_price is None):
            return round((self.product.prices.get(
                order_period=self.order.order_period
            ).sell_price * 1000) / (
                self.line_weight / self.quantity
            ), 2)
        else:
            return round((self.product_price * 1000) / (
                self.line_weight / self.quantity
            ), 2)


@receiver(post_save, sender=OrderLine)
def orderline_post_save(sender, instance, **kwargs):
    if instance.order.voucher and instance.order.voucher.discount_type is 20:
        instance.order.discount_price = float(
            instance.order.voucher.discount_amount
        ) * 0.01 * float(
            instance.order.final_subtotal if instance.order.final_subtotal != 0 else instance.order.initial_subtotal
        )
        instance.order.save()

