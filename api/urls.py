from django.urls import include, path
from django.conf.urls import url
from django.views.decorators.csrf import csrf_exempt

from core.views import CustomUserListView, UserProfileView, ChangePasswordView, \
    OrderPeriodView, UnderConstructionView, ConfigView, LogsView
from inventory.views import ProductsListView
from marketplace.views import OrdersListView, CustomerProfileView, \
    CustomerAddressView, ContactUsView, CartView, CartItemView, \
    DeliveryView, PickupPointView, ProductCategoryView, \
    FeaturedProductsView, CheckVoucherView, OrdersCountView

from allauth.account.views import ConfirmEmailView

from rest_framework.authtoken import views as rftoken_views
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'users', CustomUserListView)
router.register(r'address', CustomerAddressView)
router.register(r'products', ProductsListView)
router.register(r'orders', OrdersListView)
router.register(r'featured-products', FeaturedProductsView)
router.register(r'cart', CartView)
router.register(r'logs', LogsView)

urlpatterns = [
    url(
        r'^rest-auth/registration/account-email-verification-sent/',
        views.null_view, name='account_email_verification_sent'
    ),
    url(
        r'^rest-auth/registration/account-confirm-email/(?P<key>[-:\w]+)/$',
        ConfirmEmailView.as_view(), name='account_confirm_email'
    ),
    url(
        r'^rest-auth/registration/complete/$',
        views.complete_view, name='account_confirm_complete'
    ),
    path('rest-auth/', include('rest_auth.urls')),
    path('rest-auth/registration/', include('rest_auth.registration.urls')),
    path('request-token/', csrf_exempt(rftoken_views.obtain_auth_token)),
    path('rest-auth/profile/', UserProfileView.as_view()),
    path('rest-auth/customer-profile/', CustomerProfileView.as_view()),
    path('contactus/', ContactUsView.as_view()),
    path('cart/item/', CartItemView.as_view()),
    path('deliveries/', DeliveryView.as_view()),
    path('pickuppoints/', PickupPointView.as_view()),
    path('update-password/', ChangePasswordView.as_view()),
    path('productcategories/', ProductCategoryView.as_view()),
    path('orderperiod/', OrderPeriodView.as_view()),
    path('underconstruction/password/', UnderConstructionView.as_view()),
    path('config/', ConfigView.as_view()),
    path('voucher/', CheckVoucherView.as_view()),
    path('orders-count/', OrdersCountView.as_view()),
    url(r'^', include(router.urls)),
]
