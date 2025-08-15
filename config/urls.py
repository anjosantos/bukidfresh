from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from django.conf.urls import url
from core.views import GeneratePDF, GeneratePDF_2
from inventory.views import productList_r

urlpatterns = [
    path('admin/', admin.site.urls),
    path('bouncy/', include('django_bouncy.urls')),
    path(
        'password_reset/confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(),
        name='password_reset_confirm'
    ),
    path(
        'password_reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(),
        name='password_reset_complete'
    ),
    path('api/v1/', include('api.urls')),

    path('nested_admin/', include('nested_admin.urls')),
    path('pdf/<id>', GeneratePDF.as_view()),
    path('pdf2/<id>', GeneratePDF_2.as_view()),

    url('productList_r', productList_r.as_view(), name='productList_r'),
]
