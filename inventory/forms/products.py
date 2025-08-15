from django import forms

from inventory.models import ProductPrice


class ProductPriceForm(forms.ModelForm):
    model = ProductPrice
    fields = ['product', 'week_num', 'sell_price', 'buy_price']
