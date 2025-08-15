from rest_framework import serializers
from django.core.mail import send_mail
from django.template import loader
from django.conf import settings
from ..models import orders
from inventory.models import products
from marketplace.models import customers, deliveries, pickuppoints, vouchers
from inventory.models.products import ProductSetItem
from core.models import financials
from hashid_field.rest import HashidSerializerCharField
from inventory.serializers import ProductSerializer
from ..serializers.deliveries import DeliverySerializer
from ..serializers.customers import CustomerAddressSerializer
from ..serializers.pickuppoints import PickupPointSerializer
from core.serializers.financials import PaymentOptionSerializer
from marketplace.serializers.vouchers import VoucherSerializer
from decimal import Decimal


class FilterOrderSerializer(serializers.ListSerializer):
    def to_representation(self, data):
        request = self.context.get('request')
        if request:
            data = data.filter(buyer__user__pk=request.user.pk)
        return super(FilterOrderSerializer, self).to_representation(
            data
        )


class OrderLineSerializer(serializers.ModelSerializer):
    product = ProductSerializer()
    line_weight_text = serializers.SerializerMethodField()
    adj_line_weight_text = serializers.SerializerMethodField()
    product_price = serializers.SerializerMethodField()

    class Meta:
        model = orders.OrderLine
        fields = (
            'product', 'quantity', 'adj_quantity',
            'line_weight_text', 'adj_line_weight_text',
            'line_total_price', 'fin_total_price',
            'is_set', 'in_set', 'product_price'
        )
        read_only_fields = ('order', )

    def get_line_weight_text(self, obj):
        return obj.get_line_weight()

    def get_adj_line_weight_text(self, obj):
        return obj.get_adj_line_weight()

    def get_product_price(self, obj):
        if (obj.product_price == 0 or obj.product_price is None):
            return products.ProductPrice.objects.filter(
                product=obj.product.id, order_period=obj.order.order_period.id
            ).first().sell_price
        else:
            return obj.product_price


class OrderLineCreateSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='inventory.Product.id'
        ),
        queryset=products.Product.objects.all()
    )

    class Meta:
        model = orders.OrderLine
        fields = ('product', 'quantity', 'adj_quantity',
                  'is_set', 'in_set')
        read_only_fields = ('order', )


class OrderListSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Order.id', read_only=True
    )
    buyer = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Customer.id'
        ),
        queryset=customers.Customer.objects.all()
    )
    orderlines = OrderLineSerializer(many=True)
    delivery = DeliverySerializer()
    address = CustomerAddressSerializer()
    pickuppoint = PickupPointSerializer()
    payment_option = PaymentOptionSerializer()
    voucher = VoucherSerializer()

    class Meta:
        model = orders.Order
        fields = '__all__'
        list_serializer_class = FilterOrderSerializer


class OrderCreateSerializer(serializers.ModelSerializer):
    id = HashidSerializerCharField(
        source_field='marketplace.Order.id', read_only=True
    )
    buyer = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Customer.id'
        ),
        queryset=customers.Customer.objects.all()
    )
    orderlines = OrderLineCreateSerializer(many=True)
    delivery = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Delivery.id'
        ),
        queryset=deliveries.Delivery.objects.all()
    )
    address = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.CustomerAddress.id'
        ),
        queryset=customers.CustomerAddress.objects.all(),
        required=False, allow_null=True
    )
    pickuppoint = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.PickupPoint.id'
        ),
        queryset=pickuppoints.PickupPoint.objects.all(),
        required=False, allow_null=True
    )
    payment_option = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='core.PaymentOption.id'
        ),
        queryset=financials.PaymentOption.objects.all()
    )
    voucher = serializers.PrimaryKeyRelatedField(
        pk_field=HashidSerializerCharField(
            source_field='marketplace.Voucher.id'
        ),
        queryset=vouchers.Voucher.objects.all(),
        required=False, allow_null=True
    )
    initial_order_price = serializers.SerializerMethodField()

    class Meta:
        model = orders.Order
        fields = '__all__'
        list_serializer_class = FilterOrderSerializer

    def create(self, validated_data):
        orderlines = validated_data.pop("orderlines", False)
        order = orders.Order.objects.create(**validated_data)

        for orderline_temp in orderlines:
            orderline_wa = orderline_temp.copy()
            prod = orderline_temp['product']
            if prod.prd_type == 'set':
                orderline_temp['is_set'] = True
                qty = Decimal(orderline_temp['quantity'])
                if prod.prd_set != '':
                    prod_set_items = ProductSetItem.objects.filter(
                        set_id=prod.prd_set
                    )
                    for items in prod_set_items:
                        orderline_wa['adj_quantity'] = items.quantity * qty
                        orderline_wa['product'] = items.product
                        orderline_wa['quantity'] = items.quantity * qty
                        orderline_wa['is_set'] = False
                        orderline_wa['in_set'] = prod.prd_set
                        orderlines.append(orderline_wa.copy())

        for orderline in orderlines:
            orders.OrderLine.objects.create(**orderline, order=order)

        if order.voucher and order.voucher.discount_type is 20:
            decimal_discount_price = float(
                order.voucher.discount_amount
            ) * 0.01 * float(order.initial_subtotal)
            order.discount_price = Decimal(decimal_discount_price)
            order.save()

        subtotal = sum(line.line_total_price for line in order.orderlines.all())
        html_message = loader.render_to_string(
            'email/confirm.html',
            {
                'order': order,
                'address': order.address.__str__().replace(' ,', '') if order.address else "",
                'subtotal': subtotal,
                'final_total': order.bayong_fee + order.delivery_fee - order.discount_price + subtotal
            }
        )

        send_mail(
            f'BukidFresh order received ({order.id})',
            '', settings.EMAIL_HOST_USER,
            [order.buyer.user.email],
            fail_silently=True, html_message=html_message
        )
        return order

    def get_initial_order_price(self, obj):
        return obj.bayong_fee + obj.delivery_fee - obj.discount_price + obj.initial_subtotal
