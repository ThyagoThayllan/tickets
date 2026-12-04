from django.urls import path

from orders.views import OrderCancel
from orders.views import OrderConfirm
from orders.views import OrderCreate
from orders.views import OrderDetail
from orders.views import OrderStatus
from orders.views import Orders

app_name = 'orders'

urlpatterns = [
    path('pedidos/', Orders.as_view(), name='orders'),
    path('pedidos/novo/', OrderCreate.as_view(), name='order-create'),
    path('pedidos/<uuid:order_uuid>/', OrderDetail.as_view(), name='order'),
    path('pedidos/<uuid:order_uuid>/confirmar/', OrderConfirm.as_view(), name='order-confirm'),
    path('pedidos/<uuid:order_uuid>/cancelar/', OrderCancel.as_view(), name='order-cancel'),
    path('pedidos/<uuid:order_uuid>/status/', OrderStatus.as_view(), name='order-status'),
]
