from django.http import JsonResponse
from django.urls import reverse_lazy
from django.views import generic
from django.core import exceptions
from django.forms.models import model_to_dict
from django.contrib.auth import password_validation
from django.conf import settings
from rest_framework import generics, permissions, viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from django.utils import timezone
from constance import config

from .forms import CustomUserCreationForm
from .models import CustomUser, OrderPeriod, Log
from marketplace.models import Order, OrderLine
from .serializers import CustomUserSerializer, \
    ChangePasswordSerializer, OrderPeriodSerializer, \
    LogSerializer

from django.http import HttpResponse
from django.views.generic import View
from .utils import render_to_pdf
from django.template.loader import get_template


class SignUp(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'signup.html'
    pagination_class = None


class CustomUserListView(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomUser.objects.all()
    model = CustomUser
    serializer_class = CustomUserSerializer
    pagination_class = None


class UserProfileView(generic.TemplateView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CustomUserSerializer
    pagination_class = None

    def dispatch(self, request, *args, **kwargs):
        token = request.META.get('HTTP_AUTHORIZATION')
        if token:
            if not token.startswith('Token '):
                token = request.META.get('HTTP_PORTALTOKEN')
                if token:
                    request.user = self.login_token_user(token)
            request.user = self.login_token_user(token)
        return super().dispatch(request, *args, **kwargs)

    def login_token_user(self, token_header):
        try:
            token_header = token_header.replace('Token ', '')
            token_obj = Token.objects.get(key=token_header)
            user = token_obj.user
        except Token.DoesNotExist:
            # Return the current anonymous user
            user = self.request.user
        return user

    def user_profile(self, user):
        return {
            'user': str(user.pk),
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_superuser': user.is_superuser
        }

    def get_context_data(self, **kwargs):
        context = {}
        user = self.request.user
        if user.is_authenticated:
            context['user_profile'] = self.user_profile(user)
        return context

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(context)


class ChangePasswordView(generics.UpdateAPIView):
        serializer_class = ChangePasswordSerializer
        model = CustomUser
        permission_classes = [permissions.IsAuthenticated]

        def validate_new_password(self, value):
            password_validation.validate_password(value, self.instance)
            return value

        def get_object(self, queryset=None):
            obj = self.request.user
            return obj

        def update(self, request, *args, **kwargs):
            self.object = self.get_object()
            serializer = self.get_serializer(data=request.data)

            if serializer.is_valid():
                errors = dict()
                try:
                    password_validation.validate_password(serializer.data.get("new_password"), self.object)

                except exceptions.ValidationError as e:
                    errors['new_password'] = list(e.messages)

                if not self.object.check_password(
                    serializer.data.get("old_password")
                ):
                    errors['old_password'] = ["Wrong password.", ]

                if errors:
                    return Response(
                        errors, status=status.HTTP_400_BAD_REQUEST
                    )
                self.object.set_password(serializer.data.get("new_password"))
                self.object.save()
                return Response("Success.", status=status.HTTP_200_OK)

            return Response(
                serializer.errors, status=status.HTTP_400_BAD_REQUEST
            )


class OrderPeriodView(generics.ListCreateAPIView):
    queryset = OrderPeriod.objects.all()
    model = OrderPeriod
    serializer_class = OrderPeriodSerializer
    pagination_class = None

    def get_queryset(self):
        today = timezone.localtime()
        qs = OrderPeriod.objects.filter(
            status=20,
            start_date__lte=today,
            end_date__gte=today
        ).order_by('-delivery_date')[:1]
        return qs


class UnderConstructionView(APIView):

    def post(self, request, format=None):
        access = False
        password = request.data.get("password", "")
        if settings.UNDER_CONSTRUCTION_ACCESS == password:
            access = True

        return Response({'access': access})


class ConfigView(APIView):

    def get(self, request, format=None):
        return Response({
            'min_price': config.MINIMUM_PRICE,
            'delivery_cost': config.DELIVERY_COST,
            'pickup_cost': config.PICKUP_COST,
            'bayong_cost': config.BAYONG_COST,
            'open_next': config.STORE_NEXT_OPEN_DATE,
            'max_sticker_count': config.MAX_STICKER_COUNT
        })


class GeneratePDF(View):
    def get(self, request, *args, **kwargs):

        model = Order

        name = (model.objects.filter(id=kwargs['id']).values_list('buyer__user__first_name', flat=True).last()
                + ' ' + model.objects.filter(id=kwargs['id']).values_list('buyer__user__last_name', flat=True).last())

        date = (model.objects.filter(id=kwargs['id']).values_list('order_period__delivery_date', flat=True).last()).date().strftime("%B %d, %Y")
        if model.objects.filter(id=kwargs['id']).values_list('address', flat=True).last():
            address = (model.objects.filter(id=kwargs['id']).values_list('address__hlbnumber', flat=True).last() + ', ' +
                       model.objects.filter(id=kwargs['id']).values_list('address__barangay', flat=True).last() + ', ' +
                       model.objects.filter(id=kwargs['id']).values_list('address__citymun', flat=True).last() + ', ' +
                       model.objects.filter(id=kwargs['id']).values_list('address__zipcode', flat=True).last())
        else:
            address = ''

        model2 = OrderLine
        queryset2 = model2.objects.filter(
            order_id=kwargs['id'],
            in_set='',
            packed=True
        )

        order = model.objects.get(id=kwargs['id'])
        context = {
            "request": request,
            "invoice_id": kwargs['id'],
            "name": name,
            "date": date,
            "address": address,
            "terms": model.objects.filter(id=kwargs['id']).values_list('payment_option__name', flat=True).last(),
            "orders": queryset2,
            "bayong": model.objects.filter(id=kwargs['id']).values_list('adj_total_bayongs', flat=True).last(),
            "bayong_fee": model.objects.filter(id=kwargs['id']).values_list('bayong_fee', flat=True).last(),
            "ship_fee": model.objects.filter(id=kwargs['id']).values_list('delivery_fee', flat=True).last(),
            "disc_fee": model.objects.filter(id=kwargs['id']).values_list('discount_price', flat=True).last(),
            "subtotal": order.final_subtotal,
            "total": order.final_total_amount
        }

        pdf = render_to_pdf('reports/invoice.html', context)
        if pdf:
            response = HttpResponse(pdf, content_type='application/pdf')
            filename = "Invoice_%s.pdf" % (kwargs['id'])
            content = "inline; filename=%s" % (filename)
            download = request.GET.get("download")
            if download:
                content = "attachment; filename='%s'" % (filename)
            response['Content-Disposition'] = content
            return response
        return HttpResponse("Not found")


class GeneratePDF_2(View):

    def get(self, request, *args, **kwargs):

        model = Order
        model2 = OrderLine
        model3 = OrderPeriod

        queryset = model.objects.filter(order_period=kwargs['id'])

        orders_tab = []
        total_qty = 0
        total_wt = 0
        total_awt = 0
        total_cust_wt = 0
        total_buss_wt = 0
        count = 0
        date = model3.objects.filter(id=kwargs['id']).values_list('delivery_date', flat=True).last().date().strftime("%B %d, %Y")
        date_raw = model3.objects.filter(id=kwargs['id']).values_list('delivery_date', flat=True).last().date().strftime("%m%d%Y")

        for obj in queryset:
            count = count + 1
            queryset2 = model2.objects.filter(order_id=obj.id)
            for obj2 in queryset2:
                item_exist = False
                total_qty = total_qty + obj2.quantity
                if obj2.is_set is False:
                    total_wt += obj2.line_weight
                    if obj.bus_style == 10:
                        total_cust_wt += obj2.line_weight
                    else:
                        total_buss_wt += obj2.line_weight
                    if obj2.packed is True:
                        total_awt += obj2.adj_weight
                for order in orders_tab:
                    if obj2.product.name == order[0]:
                        order[2] = order[2] + obj2.quantity
                        if obj2.is_set is True:
                            order[3] = 0
                            order[4] = 0
                        else:
                            order[3] = order[3] + obj2.line_weight
                            if obj2.packed is True:
                                order[4] = order[4] + obj2.adj_weight
                        item_exist = True
                        break
                if item_exist is False:
                    item = []
                    item.append(obj2.product.name)
                    item.append(obj2.product.qty_type)
                    item.append(obj2.quantity)
                    if obj2.is_set is True:
                        item.append(0)
                        item.append(0)
                    else:
                        item.append(obj2.line_weight)
                        if obj2.packed is True:
                            item.append(obj2.adj_weight)
                        else:
                            item.append(0)
                    if obj2.product.sources.last():
                        item.append(obj2.product.sources.last().description)
                    else:
                        item.append("none")
                    orders_tab.append(item)

        sources_tmp = []
        for ord in orders_tab:
            sources_tmp.append(ord[5])

        def deletedup(x):
            return list(dict.fromkeys(x))

        sources_tmp = deletedup(sources_tmp)

        sources = []
        for source in sources_tmp:
            tot_qty = 0
            tot_wt = 0
            tot_awt = 0
            for ord in orders_tab:
                if ord[5] == source:
                    tot_qty += ord[2]
                    tot_wt += ord[3]
                    tot_awt += ord[4]
            src = []
            src.append(source)
            src.append('{:,}'.format(tot_qty))
            src.append('{:,}'.format(tot_wt))
            src.append('{:,}'.format(tot_awt))
            sources.append(src)

        def takeFirst(elem):
            return elem[0]

        orders_tab.sort(key=takeFirst)
        total_qty = '{:,}'.format(total_qty)
        total_wt = '{:,}'.format(total_wt)
        total_cust_wt = '{:,}'.format(total_cust_wt)
        total_buss_wt = '{:,}'.format(total_buss_wt)
        context = {
            "request": request,
            "date": date,
            "total_qty": total_qty,
            "total_wt": total_wt,
            "total_cust_wt": total_cust_wt,
            "total_buss_wt": total_buss_wt,
            "orders": orders_tab,
            "count": count,
            "sources": sources
        }

        pdf = render_to_pdf('reports/consolidated_orders.html', context)
        if pdf:
            response = HttpResponse(pdf, content_type='application/pdf')
            filename = "Consolidated Report_%s.pdf" % (date_raw)
            content = "inline; filename=%s" % (filename)
            download = request.GET.get("download")
            if download:
                content = "attachment; filename=%s" % (filename)
            response['Content-Disposition'] = content
            return response
        return HttpResponse("Not found")


class LogsView(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Log.objects.all()
    model = Log
    serializer = LogSerializer
    serializer_class = LogSerializer
    pagination_class = None
