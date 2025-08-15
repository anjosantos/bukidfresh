from django.contrib import admin
import nested_admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from .models import CustomUser, Location, Zone,\
                BankAccount, PaymentOption,\
                OrderPeriod, ExportCsvMixin,\
                GeneratePdfMixin, Log
from inventory.models import ProductPrice
from marketplace.models import Order, Delivery, OrderLine
from .forms import CustomUserCreationForm, CustomUserChangeForm,\
                LocationForm, BankAccountForm


# Changes the list display for the std UserAdmin
# https://stackoverflow.com/questions/2270537/how-to-customize-the-auth-user-admin-page-in-django-crud
UserAdmin.list_display = ('id', 'username', 'first_name', 'last_name',
                          'date_joined')


# Registration for Users (Admins)
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm


# Registration for Locations
@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    form = LocationForm
    list_display = ('id', 'zone', 'citymun', 'province', 'coordinates')


# Registration for Bank Account
@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    form = BankAccountForm
    list_display = ('account_name', 'bank_name', 'account_type')


class DeliveriesInline(admin.TabularInline):
    model = Delivery.payment_options.through


# Registration for Payment Types
# admin.site.register(PaymentOption)
@admin.register(PaymentOption)
class PaymentOptionAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    inlines = [DeliveriesInline]


class ProductPriceInline(nested_admin.NestedTabularInline):
    model = ProductPrice
    extra = 0


class OrderLinesInline(nested_admin.NestedTabularInline):
    model = OrderLine
    extra = 0
    ordering = ['product__qty_type', '-product__base_weight', 'product__name']


class OrderInline(nested_admin.NestedTabularInline):
    model = Order
    readonly_fields = [
        'initial_subtotal', 'final_subtotal',
        'bayong_fee', 'delivery_fee', 'discount_price',
        'final_total_amount',
        'bayong_for_invoice'
    ]
    ordering = ['-order_period', 'priority', 'address__citymun']
    extra = 0
    inlines = [OrderLinesInline]


@admin.register(OrderPeriod)
class OrderPeriodAdmin(
    ExportCsvMixin, GeneratePdfMixin, nested_admin.NestedModelAdmin
):
    actions = ['download_orders', 'generate_conso', 'download_customer_details']
    list_display = (
        'delivery_date', 'start_date', 'end_date', 'status'
    )
    list_editable = ['end_date', 'status']
    inlines = [ProductPriceInline, OrderInline]
    list_filter = ('delivery_date', )


# Registration for Zone
admin.site.register(Zone)


# Group not needed
admin.site.unregister(Group)

@admin.register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ['id', 'buyer', 'trigger', 'log_type', 'created']
    ordering = ['-created', ]
    search_fields = [
        'buyer__user__first_name', 'buyer__user__last_name', 'trigger',
        'log_type'
    ]
    readonly_fields = ['created']
