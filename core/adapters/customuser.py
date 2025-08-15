from allauth.account.adapter import DefaultAccountAdapter

from django.db import transaction
from django.contrib.auth.models import Group
from django.contrib.sites.shortcuts import get_current_site

from marketplace.models import Customer, Cart


class CustomUserAdapter(DefaultAccountAdapter):
    @transaction.atomic
    def save_user(self, request, user, form, commit=True):
        user = super().save_user(request, user, form, commit)
        data = form.cleaned_data
        user.first_name = data.get('first_name', '')
        user.last_name = data.get('last_name', '')
        user.save()

        email = data.get('email', '')
        user_type = request.data.get('user_type', '')
        if user_type == "marketplace":
            customer = Customer.objects.filter(user__email=email).first()
            if not customer:
                customer = Customer(
                    mobile=request.data.get('mobile', ''),
                    user=user
                )
            customer.user = user
            customer.save()

            cart = Cart.objects.filter(customer=customer).first()
            if not cart:
                cart = Cart(customer=customer)
                cart.save()

        return user

    def clean_username(self, username, shallow=False):
        if not username:
            return username

        return super().clean_username(username, shallow)
