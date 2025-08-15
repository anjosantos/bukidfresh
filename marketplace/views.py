from django.http import JsonResponse
from django.shortcuts import render
from django.views import generic
from django.utils import timezone
from rest_framework import generics, status, permissions, viewsets, decorators, parsers
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token

from .models import Order, Customer, CustomerAddress, ContactUs,\
    Cart, CartItem, Delivery, PickupPoint, ProductCategory,\
    FeaturedProduct, Voucher
from .serializers import OrderListSerializer, CustomerSerializer,\
    CustomerAddressSerializer, ContactUsSerializer, CartSerializer,\
    CartItemSerializer, DeliverySerializer, PickupPointSerializer,\
    OrderCreateSerializer, ProductCategorySerializer,\
    FeaturedProductsSerializer


class OrdersListView(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Order.objects.all()
    model = Order
    pagination_class = None

    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderListSerializer

    def get_queryset(self):
        return Order.objects.all().order_by('-created')

    @decorators.action(
        detail=True,
        methods=['PUT'],
        serializer_class=OrderListSerializer,
        parser_classes=[parsers.MultiPartParser],
    )
    def received(self, request, pk):
        obj = self.get_object()
        serializer = self.serializer_class(
            obj,
            data=request.data,
            partial=True
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status.HTTP_400_BAD_REQUEST
            )

        if request.user.customer.pk != obj.buyer.pk:
            return Response(
                "Privileges Error",
                status.HTTP_400_BAD_REQUEST
            )

        obj.status = 30  # Update to status received
        obj.save()
        return Response(
            "Order Updated",
            status.HTTP_200_OK
        )


class OrdersCountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = self.request.user.pk
        return Response({
            'open_orders_count': Order.objects.filter(
                buyer__user__pk=user, status=10
            ).count(),
            'delivered_orders_count': Order.objects.filter(
                buyer__user__pk=user, status=30
            ).count(),
        })


class CustomerProfileView(generic.TemplateView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CustomerSerializer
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
        serializer = CustomerSerializer(user.customer)
        return serializer.data

    def get_context_data(self, **kwargs):
        context = {}
        user = self.request.user
        if user.is_authenticated:
            context['user_profile'] = self.user_profile(user)
        return context

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(context)


class CustomerAddressView(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomerAddress.objects.all()
    model = CustomerAddress
    serializer = CustomerAddressSerializer
    serializer_class = CustomerAddressSerializer
    pagination_class = None


class ContactUsView(generics.ListCreateAPIView):
    queryset = ContactUs.objects.all()
    model = ContactUs
    serializer = ContactUsSerializer
    serializer_class = ContactUsSerializer
    pagination_class = None

    def get_permissions(self):
        if self.request.method == 'GET':
            self.permission_classes = [permissions.IsAdminUser]
        else:
            self.permission_classes = [permissions.AllowAny]

        return super(ContactUsView, self).get_permissions()


class CartView(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Cart.objects.all()
    model = Cart
    serializer = CartSerializer
    serializer_class = CartSerializer
    pagination_class = None

    @decorators.action(
        detail=True,
        methods=['PUT'],
        serializer_class=CartSerializer,
        parser_classes=[parsers.MultiPartParser],
    )
    def deleteall(self, request, pk):
        obj = self.get_object()
        obj.cartitems.all().delete()
        return Response(
            "Cart Items Deleted",
            status.HTTP_200_OK
        )


class CartItemView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CartItem.objects.all()
    model = CartItem
    serializer = CartItemSerializer
    serializer_class = CartItemSerializer
    pagination_class = None


class DeliveryView(generics.ListCreateAPIView):
    queryset = Delivery.objects.all()
    model = Delivery
    serializer = DeliverySerializer
    serializer_class = DeliverySerializer
    pagination_class = None


class PickupPointView(generics.ListCreateAPIView):
    queryset = PickupPoint.objects.all()
    model = PickupPoint
    serializer = PickupPointSerializer
    serializer_class = PickupPointSerializer
    pagination_class = None


class ProductCategoryView(generics.ListCreateAPIView):
    queryset = ProductCategory.objects.all()
    model = ProductCategory
    serializer = ProductCategorySerializer
    serializer_class = ProductCategorySerializer
    pagination_class = None


class FeaturedProductsView(viewsets.ModelViewSet):
    queryset = FeaturedProduct.objects.all()
    model = FeaturedProduct
    serializer = FeaturedProductsSerializer
    serializer_class = FeaturedProductsSerializer
    pagination_class = None

    def get_queryset(self):
        qs = FeaturedProduct.objects.filter(status=20).order_by('-priority')
        return qs


class CheckVoucherView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, format=None):
        code = request.data.get("code", "")
        user = self.request.user.pk

        try:
            today = timezone.localtime()
            voucher = Voucher.objects.filter(
                code__iexact=code,
                status=10,
                start_date__lte=today,
                end_date__gte=today
            ).order_by('-created').first()
            if voucher:
                your_orders_count = Order.objects.filter(
                    buyer__user__pk=user, voucher__pk=str(voucher.id)
                ).count()
                all_orders_count = Order.objects.filter(
                    voucher__pk=str(voucher.id)
                ).count()
                if voucher.allowed_usage_per_user > your_orders_count and (
                    voucher.max_usage == 0 or (
                        voucher.max_usage > 0 and
                        all_orders_count <= voucher.max_usage
                    )
                ):
                    return Response({
                        'valid': True,
                        'voucher': str(voucher.id),
                        'payment_option': str(voucher.payment_option_id),
                        'pickuppoint': str(voucher.pickuppoint_id),
                        'isPercentage': voucher.discount_type is 20,
                        'discount_amount': voucher.discount_amount,
                        'min_amount': voucher.min_amount
                    })
                else:
                    return Response({
                        'valid': False, 'error': "Exceeded maximum usage of voucher."
                    })
            else:
                return Response({'valid': False, 'error': "Invalid voucher."})
        except Voucher.DoesNotExist:
            return Response({'valid': False, 'error': "Invalid voucher."})
