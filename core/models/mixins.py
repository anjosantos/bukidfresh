from django.db import models
from phone_field import PhoneField
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.shortcuts import reverse
from django.core.mail import send_mail, EmailMessage
from django.conf import settings
from django.template import loader
from django.db.models import Q
from ..utils import render_to_pdf_file

import csv
import webbrowser
import codecs


class UserDetailsMixin(models.Model):
    """
    Mixin class to determine the type of user logged in plus
    any additional common user fields
    """
    COOP_ASSIGNEE = 1
    COOP_FARMER = 2
    BUYER_ASSIGNEE = 3
    CUSTOMER = 4
    UTYPE_CHOICES = (
        (COOP_ASSIGNEE, 'Cooperative Assignee'),
        (COOP_FARMER, 'Cooperative Farmer'),
        (BUYER_ASSIGNEE, 'Buyer Assignee'),
        (CUSTOMER, 'End Customer'),
    )

    utype = models.PositiveIntegerField('User Type',
                                        choices=UTYPE_CHOICES,
                                        null=True)
    mobile = PhoneField('Mobile Number', blank=True)
    title = models.CharField('Title or Designation',
                             max_length=100,
                             blank=True)

    class Meta:
        abstract = True


class TimeStampMixin(models.Model):
    created = models.DateTimeField(auto_now_add=True, editable=False)
    modified = models.DateTimeField(auto_now=True, editable=False)

    class Meta:
        abstract = True


class PhoneAndFaxMixin(models.Model):
    phone_number = PhoneField(blank=True)
    fax_number = PhoneField(blank=True)

    class Meta:
        abstract = True


class ExportCsvMixin:
    def export_as_csv(self, request, queryset):

        meta = self.model._meta
        field_names = [field.name for field in meta.fields]

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment;\
                                            filename={}.csv'.format(meta)
        writer = csv.writer(response)

        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([getattr(obj, field) for field in field_names])

        return response

    def download_customer_details(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment;\
                                            filename={}.csv'.format(
                                                'Customer Details')
        response.write(codecs.BOM_UTF8)
        writer = csv.writer(response)
        # customers
        for period in queryset:
            model = self.inlines[1].model
            queryset2 = model.objects.filter(
                order_period=period
            ).order_by(
                'priority', 'address__citymun'
            )

            field_names = ['id', 'firstname', 'lastname', 'email',
                           'mobile', 'order_period', 'bayong_for_delivery',
                           'bayong_for_invoice', 'initial_subtotal',
                           'payment_option', 'hlbnumber', 'barangay',
                           'city', 'zipcode', 'pickuppoint', 'remarks',
                           'bayong_to_return', 'created', 'bayong_fee',
                           'delivery_fee', 'discount_price', 'final_subtotal',
                           'final_total_amount', 'voucher']

            writer.writerow(field_names)

            for obj in queryset2:
                writer.writerow([getattr(obj, field) for field in field_names])

        writer.writerow('')

        # orders
        for period in queryset:
            model = self.inlines[1].model
            model2 = self.inlines[1].inlines[0].model
            queryset2 = model.objects.filter(
                order_period=period
            ).order_by(
                'priority', 'address__citymun'
            )

            field_names = [ 'order_id', 'product', 'packed', 'quantity',
                            'line_weight', 'adj_quantity', 'adj_weight',
                            'is_set', 'in_set', 'prd_type', 'product_price',
                            'special_price' ]
            writer.writerow(field_names)

            for obj in queryset2:
                queryset3 = model2.objects.filter(order_id=obj.id).order_by(
                    '-is_set', '-in_set', 'product__qty_type',
                    '-product__base_weight', 'product__name'
                )
                for obj2 in queryset3:
                    writer.writerow(
                        [getattr(obj2, field)for field in field_names]
                    )

        return response

    def download_orders(self, request, queryset):

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment;\
                                            filename={}.csv'.format(
                                                'Orders')
        response.write(codecs.BOM_UTF8)

        writer = csv.writer(response)
        # Produce reference
        model1 = self.inlines[0].model
        queryset1 = model1.objects.filter(
            order_period=queryset[0]
            ).order_by('product')

        field_names1 = [
            'product', 'base_weight_orig', 'sell_price',
            'bayong_alloc'
        ]
        writer.writerow(field_names1)

        for obj1 in queryset1:
            writer.writerow([getattr(obj1, field) for field in field_names1])

        # Customers
        writer.writerow('')
        model2 = self.inlines[1].model
        queryset2 = model2.objects.filter(
            order_period=queryset[0]
        ).order_by(
            'priority', 'address__citymun'
        )

        field_names2 = ['id', 'firstname', 'lastname', 'email',
                        'mobile', 'order_period', 'bayong_for_delivery',
                        'bayong_for_invoice', 'initial_subtotal',
                        'payment_option', 'hlbnumber', 'barangay',
                        'city', 'zipcode', 'pickuppoint', 'remarks',
                        'bayong_to_return', 'created', 'bayong_fee',
                        'delivery_fee', 'discount_price', 'final_subtotal',
                        'final_total_amount', 'voucher']

        writer.writerow(field_names2)

        for obj2 in queryset2:
            writer.writerow([getattr(obj2, field) for field in field_names2])

        # orderlines
        writer.writerow('')
        model3 = self.inlines[1].inlines[0].model

        field_names3 = ['order_id', 'product', 'quantity',
                        'line_weight', 'adj_quantity', 'adj_weight',
                        'is_set', 'in_set', 'prd_type']
        writer.writerow(field_names3)

        for obj2 in queryset2:
            queryset3 = model3.objects.filter(order_id=obj2.id).order_by(
                '-is_set', '-in_set', 'product__qty_type',
                '-product__base_weight', 'product__name'
            )
            for obj3 in queryset3:
                writer.writerow(
                    [getattr(obj3, field)for field in field_names3]
                )

        return response


class GeneratePdfMixin:
    def generate_invoice(self, request, queryset):

        for obj in queryset:
            return HttpResponseRedirect('/b/pdf/{}'.format(obj.id))

    def generate_conso(self, request, queryset):

        for obj in queryset:
            return HttpResponseRedirect('/b/pdf2/{}'.format(obj.id))


class EmailMixin:
    def email_invoice(self, request, queryset):
        from marketplace.models import Order
        for obj in queryset:
            context = {
                "request": request,
                "invoice_id": obj.id,
                "name": f'{obj.buyer.user.first_name} {obj.buyer.user.last_name}',
                "date": obj.order_period.delivery_date.date().strftime("%B %d, %Y"),
                "address": obj.address.__str__().replace(' ,', '') if obj.address else "",
                "terms": obj.payment_option.name,
                "orders": obj.orderlines.filter(packed=True, in_set=''),
                "bayong": obj.adj_total_bayongs,
                "bayong_fee": obj.bayong_fee,
                "ship_fee": obj.delivery_fee,
                "disc_fee": obj.discount_price,
                "subtotal": obj.final_subtotal,
                "total": obj.final_total_amount
            }

            pdf = render_to_pdf_file('reports/invoice.html', context)
            html_message = loader.render_to_string(
                'email/invoice.html',
                {
                    'order': obj,
                    'request': request
                }
            )

            msg = EmailMessage(
                f'BukidFresh Sales Invoice ({obj.id})',
                html_message, settings.EMAIL_HOST_USER,
                [obj.buyer.user.email],
                # ['anjo.emagsasaka@gmail.com', 'ej@bukidfresh.com'],
            )
            msg.content_subtype = "html"
            msg.attach('invoice.pdf', pdf, 'application/pdf')
            msg.send(fail_silently=True)

            Order.objects.update_or_create(
                    id=obj.id,
                    defaults={
                        "email_sent": True,
                    }
                )


class EmailMixin2:
    def followup_email_invoice(self, request, queryset):
        from marketplace.models import Order
        for obj2 in queryset:
            query = Order.objects.filter(buyer=obj2.id,).filter(~Q(status=40)).filter(~Q(status=10))
            total = 0
            for orders in query:
                total += orders.final_total_amount
            html_message = loader.render_to_string(
                    'email/followup_invoice.html',
                    {
                        'details': obj2,
                        'orders': query,
                        'total': total,
                        'request': request,
                        'cust_id': obj2.id
                    }
                )

            msg = EmailMessage(
                f'BukidFresh Request for Payment for Customer ID# {obj2.id}',
                html_message, settings.EMAIL_HOST_USER,
                [obj2.user.email],
                # ['ej@bukidfresh.com'],
            )
            for obj in query:
                context = {
                    "request": request,
                    "invoice_id": obj.id,
                    "name": f'{obj.buyer.user.first_name} {obj.buyer.user.last_name}',
                    "date": obj.order_period.delivery_date.date().strftime("%B %d, %Y"),
                    "address": obj.address.__str__().replace(' ,', '') if obj.address else "",
                    "terms": obj.payment_option.name,
                    "orders": obj.orderlines.filter(packed=True, in_set=''),
                    "bayong": obj.adj_total_bayongs,
                    "bayong_fee": obj.bayong_fee,
                    "ship_fee": obj.delivery_fee,
                    "disc_fee": obj.discount_price,
                    "subtotal": obj.final_subtotal,
                    "total": obj.final_total_amount
                }

                pdf = render_to_pdf_file('reports/invoice.html', context)

                msg.content_subtype = "html"
                msg.attach(f'{obj.order_period.delivery_date.date().strftime("%B %d, %Y")} invoice.pdf', pdf, 'application/pdf')

            msg.send(fail_silently=True)
