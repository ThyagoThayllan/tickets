from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest
from django.http import HttpResponse
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.urls import reverse
from django.views.generic import TemplateView
from django.views.generic import View

from events.models import TicketBatch
from orders.exceptions import OrderError
from orders.forms import PurchaseForm
from orders.mixins import OrderPaymentUpdate
from orders.models import Order
from orders.services import OrderService
from payments.exceptions import GatewayError
from payments.services import PaymentService


class OrderCancel(OrderPaymentUpdate):
    action = 'cancel'

    success_message = 'Pedido cancelado.'


class OrderConfirm(OrderPaymentUpdate):
    action = 'approve'

    success_message = 'Pagamento confirmado. Seus ingressos foram gerados.'


class OrderCreate(LoginRequiredMixin, View):
    """Called by AJAX: creates the order, generates its PIX and answers in JSON."""

    def post(self, request: HttpRequest) -> JsonResponse:
        form = PurchaseForm(request.POST)

        if not form.is_valid():
            error_message = ' '.join(error for errors in form.errors.values() for error in errors)

            return JsonResponse({'error': error_message}, status=400)

        ticket_batch = get_object_or_404(TicketBatch, uuid=form.cleaned_data['ticket_batch_uuid'])

        try:
            order = OrderService.create_order(
                request.user,
                ticket_batch,
                form.cleaned_data['quantity'],
            )
        except OrderError as error:
            return JsonResponse({'error': str(error)}, status=400)

        try:
            PaymentService.create_pix_payment(order)
        except GatewayError as error:
            return JsonResponse({'error': str(error)}, status=502)

        redirect_url = reverse('orders:order', args=[order.uuid])

        return JsonResponse({'redirect_url': redirect_url}, status=201)


class OrderDetail(LoginRequiredMixin, TemplateView):
    template_name = 'orders/order.html'

    def get(self, request: HttpRequest, order_uuid) -> HttpResponse:
        order = get_object_or_404(
            Order.objects.select_related('payment', 'ticket_batch__event'),
            user=request.user,
            uuid=order_uuid,
        )

        return render(request, self.template_name, {'order': order})


class Orders(LoginRequiredMixin, TemplateView):
    template_name = 'orders/orders.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        orders = Order.objects.select_related('ticket_batch__event').filter(user=request.user)

        return render(request, self.template_name, {'orders': orders})


class OrderStatus(LoginRequiredMixin, View):
    """Answers in JSON the situation of an order and of its payment."""

    raise_exception = True

    def get(self, request: HttpRequest, order_uuid) -> JsonResponse:
        order = get_object_or_404(
            Order.objects.select_related('payment'),
            user=request.user,
            uuid=order_uuid,
        )

        # An order has no payment when it couldn't be generated in the gateway
        payment = getattr(order, 'payment', None)

        payment_data = None

        if payment:
            payment_data = {'status': payment.get_status_display(), 'pix_code': payment.pix_code}

        return JsonResponse(
            {
                'order': order.uuid,
                'status': order.get_status_display(),
                'total_amount': order.total_amount,
                'payment': payment_data,
            }
        )
