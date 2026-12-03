from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.views import View


from orders.exceptions import OrderError
from payments.exceptions import GatewayError
from payments.exceptions import PaymentError
from payments.models import Payment
from payments.services import PaymentService


class OrderPaymentUpdate(LoginRequiredMixin, View):
    """Base of the actions over the payment of an order. Subclasses define the action."""

    action: str

    success_message: str

    def post(self, request: HttpRequest, order_uuid) -> HttpResponse:
        payment = get_object_or_404(Payment, order__user=request.user, order__uuid=order_uuid)

        try:
            PaymentService.update_pix_payment(payment, self.action)
        except (GatewayError, OrderError, PaymentError) as error:
            messages.error(request, str(error))
        else:
            messages.success(request, self.success_message)

        return redirect('orders:order', order_uuid=order_uuid)
