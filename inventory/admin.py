import csv
import io
from django.urls import path
from django.shortcuts import redirect, render
from django.contrib import admin

from .models import Product, ProductPrice, ProductImage, Source, ProductSet
from .models import ProductSetItem

from core.forms import CsvImportForm
from core.models import OrderPeriod


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description']
    ordering = ['name', ]


class SourceInline(admin.TabularInline):
    model = Product.sources.through
    extra = 1


class CategoryInline(admin.TabularInline):
    model = Product.category.through
    extra = 1


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductPriceInline(admin.TabularInline):
    model = ProductPrice
    extra = 0


class ProductSetItemInline(admin.TabularInline):
    model = ProductSetItem
    fields = ['product', 'is_active', 'quantity']
    readonly_fields = ['is_active']
    extra = 3


@admin.register(ProductSet)
class ProductSetAdmin(admin.ModelAdmin):
    list_display = ['name']
    ordering = ['name', ]
    inlines = [ProductSetItemInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'farm_method', 'base_weight', 'qty_type',
                    'bayong_base_alloc', 'stock', 'status']
    list_editable = ['stock', 'status']
    list_filter = ['status']
    inlines = [
        ProductImageInline, SourceInline, CategoryInline, ProductPriceInline
    ]
    change_list_template = 'entities/products_changelist.html'
    search_fields = ['name']
    ordering = ['-status', 'name']

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-product-csv/', self.import_product_csv),
        ]
        return my_urls + urls

    def import_product_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            for column in csv.reader(io_string, delimiter=',', quotechar="|"):

                if column[4] == 'Active':
                    stat = 20
                else:
                    stat = 10

                Product.objects.update_or_create(
                    name=column[0],
                    defaults={
                        "base_weight": column[1],
                        "qty_type": column[2],
                        "bayong_base_alloc": column[3],
                        "status": stat,
                        "stock": column[7]
                    }
                )
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )


@admin.register(ProductPrice)
class ProductPriceAdmin(admin.ModelAdmin):
    list_display = ['product', 'base_weight', 'order_period',
                    'sell_price', 'buy_price', 'bayong_alloc']
    list_editable = ['sell_price', 'buy_price', 'bayong_alloc']
    list_filter = ['order_period']
    ordering = ['order_period', 'product']

    change_list_template = 'entities/productsprices_changelist.html'

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-price-csv/', self.import_price_csv),
        ]
        return my_urls + urls

    def import_price_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            data_set = csv_file.read().decode('UTF-8')
            io_string = io.StringIO(data_set)
            next(io_string)
            period = OrderPeriod.objects.get(status=20)
            for column in csv.reader(io_string, delimiter=',', quotechar="|"):
                if column[4] == 'Active':
                    produce = Product.objects.get(name=column[0])
                    ProductPrice.objects.update_or_create(
                        order_period=period,
                        product=produce,
                        defaults={
                            "sell_price": column[5],
                            "buy_price": column[6],
                        }
                    )
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )
