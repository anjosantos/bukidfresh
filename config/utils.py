from marketplace.models import Order, Cart, CartItem
from core.models import OrderPeriod


def count_orders():
    return Order.objects.filter(order_period__status=20).count()


def count_cart():
    model1 = CartItem
    queryset1 = model1.objects.all()
    outtab = []
    val = 0
    for cartitem in queryset1:
        if cartitem.cart not in outtab:
            outtab.append(cartitem.cart)
            val += 1
    return val
