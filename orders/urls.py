from django.urls import path

from orders.views import OrderCreate
from orders.views import OrderDetail

app_name = 'orders'

urlpatterns = [
    path('pedidos/novo/', OrderCreate.as_view(), name='order-create'),
    path('pedidos/<uuid:order_uuid>/', OrderDetail.as_view(), name='order'),
]
