from django.shortcuts import render
from django.db.models import Max, Q
from rest_framework import generics, status, permissions, viewsets
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Product
from marketplace.models import Order, OrderLine
from core.models import OrderPeriod
from core.models.customuser import CustomUser
from .serializers import ProductSerializer

from datetime import datetime
from dateutil import parser

from django.views.generic import View
from decimal import Decimal

class ProductsListView(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    model = Product
    serializer = ProductSerializer
    serializer_class = ProductSerializer
    pagination_class = PageNumberPagination

    def get_queryset(self):
        qs = Product.objects.filter(status=20).annotate(
            latest_price=Max('prices__created')
        )
        categories = self.request.query_params.get('category', None)
        q = self.request.query_params.get('q', None)

        if categories:
            category_list = categories.split(',')
            for category in category_list:
                qs = qs.filter(category__code=category)

        if q:
            qs = qs.filter(Q(name__icontains = q) | Q(description__icontains = q))

        return qs.order_by('latest_price')


class productList_r(View):
    def get(self, request, *args, **kwargs):

        model1 = OrderPeriod
        model2 = Product
        queryset1 = model1.objects.all()
        queryset2 = model2.objects.all()

        if 'updatePrice' in request.GET:
            orderIds = request.GET.getlist('seltab')
            item = request.GET['item']
            price = request.GET['price']
            produce = model2.objects.get(name=item)

            for orderid in orderIds:
                order = OrderLine.objects.get(order=orderid, product=produce)
                order.product_price = Decimal(price)
                order.save(update_fields=['product_price'])

            context = {
                    "request": request,
                    "periods": queryset1,
                    "products": queryset2,
                    "update": True,
                }   
        else:
            model3 = OrderLine
            # queryset3 = model3.objects.all()

            if 'period' not in request.GET:
                context = {
                    "request": request,
                    "periods": queryset1,
                    "products": queryset2
                }
            else:
                a = request.GET['product']
                b = request.GET['period']

                if (b != '*' and b != ''):
                    b = parser.parse(b)
                    queryset4 = model1.objects.filter(delivery_date=b)
                else:
                    queryset4 = model1.objects.all()

                if (a != '*' and a != ''):
                    queryset3 = model3.objects.filter(product__name=a)
                    if (b != '*' and b != ''):
                        queryset3 = model3.objects.filter(product__name=a, order__order_period__delivery_date=b)
                else:
                    queryset3 = model3.objects.all()
                    if (b != '*' and b != ''):
                        queryset3 = model3.objects.filter(order__order_period__delivery_date=b)

                context = {
                    "request": request,
                    "periods": queryset1,
                    "products": queryset2,
                    "item": a,
                    "outproducts": queryset3,
                    "outperiods": queryset4
                }

        return render(
            request, "reports/r_products.html", context
        )
