import csv
import io
from decimal import Decimal

from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect, render
from .models import PickupPoint, Customer, CustomerAddress, Order, OrderLine,\
    Delivery, Cart, CartItem, ContactUs, ProductCategory, FeaturedProduct,\
    Voucher, Sticker
from core.models import ExportCsvMixin, GeneratePdfMixin, EmailMixin,\
    EmailMixin2
from core.forms.utils import CsvImportForm
from inventory.models.products import Product

from django.db.models import Q, Count, Subquery


@admin.register(PickupPoint)
class PickupPointAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description']
    ordering = ['name', ]


class CustomerAddressInline(admin.TabularInline):
    model = CustomerAddress
    extra = 0


class StickersInline(admin.TabularInline):
    extra = 1


class UnpaidOrdersInline(admin.TabularInline):
    model = Order
    list_display = ['id', 'status', 'final_total_amount']
    readonly_fields = ['id', 'status', 'final_total_amount']
    exclude = ['order_period', 'bus_style', 'status', 'priority', 'delivery',
               'pickuppoint', 'address', 'remarks', 'bayong_to_return',
               'total_bayongs', 'adj_total_bayongs', 'bayong_fee',
               'delivery_fee', 'discount_price', 'created', 'voucher',
               'packer', 'email_sent', 'payment_option']
    show_change_link = True

    extra = 0

    def get_queryset(self, request):
        qs = super(UnpaidOrdersInline, self).get_queryset(request)
        return qs.order_by('status')

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Customer)
class CustomerAdmin(ExportCsvMixin, EmailMixin2, admin.ModelAdmin):
    actions = ['export_as_csv', 'followup_email_invoice']
    list_display = ['__str__', 'user', 'unpaid_orders', 'bayong_onhand',
                    'sticker_count']
    inlines = [CustomerAddressInline, UnpaidOrdersInline]
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    readonly_fields = ['name', 'email', 'number']
    exclude = ['title']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        annot1 = Count('stickers', distinct=True, filter=Q(stickers__status=10))
        annot2 = Count('orders', distinct=True, filter=~Q(orders__status=40))
        qs = qs.annotate(
            _sticker_count=annot1
            ).annotate(
                _unpaid_orders=annot2
        ).order_by('-_sticker_count', '-_unpaid_orders')

        return qs

    def sticker_count(self, obj):
        return obj._sticker_count

    def unpaid_orders(self, obj):
        return obj._unpaid_orders

    unpaid_orders.short_description = 'Unpaid Orders'
    unpaid_orders.admin_order_field = '-_unpaid_orders'
    sticker_count.short_description = 'Sticker count'
    sticker_count.admin_order_field = '-_sticker_count'


class OrderLineInline(admin.TabularInline):
    model = OrderLine
    extra = 0
    fields = ['product', 'quantity', 'line_weight', 'product_price',
              'special_price', 'adj_quantity', 'adj_weight', 'packed',
              'line_total_price', 'fin_total_price', 'bayong',
              'is_set', 'in_set']

    list_display = ['adj_quantity', 'adj_weight', 'packed']
    readonly_fields = ['bayong', 'is_set', 'in_set',
                       'line_total_price', 'fin_total_price']
    ordering = ['-is_set', '-in_set', 'product__qty_type',
                '-product__base_weight', 'product__name']


@admin.register(Order)
class OrderAdmin(
    ExportCsvMixin, GeneratePdfMixin, EmailMixin, admin.ModelAdmin
):
    change_list_template = 'entities/orderlinesupd_changelist.html'
    actions = ['export_as_csv', 'generate_invoice', 'email_invoice']
    list_display = ['id', 'buyer', 'email', 'mobile', 'order_period',
                    'bayong_for_delivery', 'ready_to_ship', 'incomplete',
                    'status', 'priority', 'payment_option', 'final_subtotal',
                    'final_total_amount', 'email_sent']
    list_editable = ['priority', 'status']
    list_filter = ['status']
    inlines = [OrderLineInline, ]
    search_fields = ['buyer__user__first_name', 'buyer__user__last_name']
    ordering = ['-order_period__delivery_date', 'priority', 'address__citymun']
    readonly_fields = [
        'mobile', 'email', 'inc_items',
        'initial_subtotal', 'final_subtotal',
        'final_total_amount', 'created'
    ]
    date_hierarchy = 'order_period__delivery_date'

    def ready_to_ship(self, obj):
        if obj.orderlines.filter(packed=True).count() > 0:
            return True
        else:
            return False

    if ready_to_ship:
        ready_to_ship.boolean = True
    else:
        ready_to_ship.boolean = False

    def incomplete(self, obj):
        if obj.inc_items:
            return True
        else:
            return False
    if incomplete:
        incomplete.boolean = True
    else:
        incomplete.boolean = False

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-orderlineupd-csv/', self.import_orderlineupd_csv),
            path('import-ordersortupd-csv/', self.import_ordersortupd_csv),
        ]
        return my_urls + urls

    def import_orderlineupd_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            for column in csv.reader(io_string, delimiter=',', quotechar="|"):
                produce = Product.objects.get(name=column[1])
                isset = False
                if column[4] == 'TRUE':
                    isset = True
                order = Order.objects.get(id=column[0])
                qt = Decimal(column[2])
                OrderLine.objects.update_or_create(
                    order=order,
                    product=produce,
                    is_set=isset,
                    in_set=column[5],
                    special_price=column[3],
                    defaults={
                        "quantity": qt,
                    }
                )
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )

    def import_ordersortupd_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            for column in csv.reader(io_string, delimiter=',', quotechar="|"):
                sort = Decimal(column[1])
                if column[2] == '':
                    stat = 10
                elif column[2] == 'SHIPPED':
                    stat = 20
                elif column[2] == 'DELIVERED':
                    stat = 30
                elif column[2] == 'PAID':
                    stat = 40

                Order.objects.update_or_create(
                    id=column[0],
                    defaults={
                        "status": stat,
                        "priority": sort,
                    }
                )
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )


class PaymentOptionsInline(admin.TabularInline):
    model = Delivery.payment_options.through


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description']
    ordering = ['name', ]
    inlines = [PaymentOptionsInline, ]


class CartItemInline(admin.TabularInline):
    model = CartItem


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['customer', 'mobile', 'email', 'has_items']
    inlines = [CartItemInline, ]
    search_fields = ['customer__user__first_name', 'customer__user__last_name']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(
            _has_items=Count(
                'cartitems'
            )
        ).order_by('-_has_items')

        return qs

    def has_items(self, obj):
        return obj._has_items

    has_items.short_description = 'Cart items'
    has_items.admin_order_field = '-_has_items'


@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'number', 'email_address', 'purpose']
    ordering = ['id', ]


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'code']
    ordering = ['name', ]


@admin.register(FeaturedProduct)
class FeaturedProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'priority', 'status']
    ordering = ['created', ]


@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    change_list_template = 'entities/vouchers_changelist.html'
    list_display = ['id', 'code', 'start_date', 'end_date', 'status']
    ordering = ['created', ]

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-vouchers-csv/', self.import_voucherupl_csv),
        ]
        return my_urls + urls

    def import_voucherupl_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            for column in csv.reader(io_string, delimiter=',', quotechar="|"):
                if column[3] == 'Active':
                    status = 10
                else:
                    status = 20

                if column[3] == 'Amount':
                    disc_type = 10
                else:
                    disc_type = 20

                if column[7] == '':
                    pickuppoint = None
                else:
                    pickuppoint = column[7]

                if column[8] == '':
                    paymentoption = None
                else:
                    paymentoption = column[8]

                if column[10] == '':
                    max_usage = 0
                else:
                    max_usage = column[10]

                Voucher.objects.update_or_create(
                    code=column[0],
                    start_date=column[1],
                    end_date=column[2],
                    status=status,
                    allowed_usage_per_user=column[4],
                    discount_type=disc_type,
                    discount_amount=column[6],
                    min_amount=column[9],
                    pickuppoint=pickuppoint,
                    payment_option=paymentoption,
                    max_usage=max_usage
                )
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )


@admin.register(Sticker)
class StickerAdmin(admin.ModelAdmin):
    raw_id_fields = ['order', 'customer']
    list_display = ['id', 'status', 'order', 'customer']
    ordering = ['created', ]
    search_fields = ['customer__user__first_name', 'customer__user__last_name',
                     'customer__user__email', 'order__id']
