from django.db import transaction

from orders.models import Order
from orders.services import OrderService
from payments.exceptions import GatewayError
from payments.exceptions import PaymentError
from payments.gateway import JuntosSeFazGateway
from payments.models import Payment


class PaymentService:
    """Connects an order to its PIX payment in the gateway."""

    # Status returned by the gateway: (status of the payment, status of the released order)
    UNPAID_STATUSES = {
        'cancelled': (Payment.CANCELED, Order.CANCELED),
        'declined': (Payment.DECLINED, Order.FAILED),
        'expired': (Payment.EXPIRED, Order.EXPIRED),
        'failed': (Payment.FAILED, Order.FAILED),
    }

    @classmethod
    @transaction.atomic
    def apply_gateway_response(cls, payment: Payment, data: dict) -> Payment:
        """Updates the payment and its order according to the status informed by the gateway."""
        payment = Payment.objects.select_for_update(of=('self',)).get(pk=payment.pk)

        payment_status_from_gateway = data.get('status')

        if payment_status_from_gateway == 'pending':
            return payment

        if payment_status_from_gateway == 'approved':
            payment_status_to_update = Payment.APPROVED

        if payment_status_from_gateway in cls.UNPAID_STATUSES:
            payment_status_to_update = cls.UNPAID_STATUSES[payment_status_from_gateway][0]

        is_invalid_payment_status = (
            payment_status_from_gateway != 'approved'
            and payment_status_from_gateway not in cls.UNPAID_STATUSES
        )

        if is_invalid_payment_status:
            raise GatewayError('O serviço de pagamento retornou uma situação desconhecida.')

        current_payment_status = payment.status

        if current_payment_status == payment_status_to_update:
            return payment

        if current_payment_status != Payment.PENDING:
            raise PaymentError('Este pagamento já foi finalizado.')

        if payment_status_to_update == Payment.APPROVED:
            OrderService.mark_order_paid(payment.order)
        else:
            OrderService.release_order(
                payment.order, cls.UNPAID_STATUSES[payment_status_from_gateway][1]
            )

        payment.raw_response = data
        payment.status = payment_status_to_update
        payment.save()

        return payment

    @classmethod
    def create_pix_payment(cls, order: Order) -> Payment:
        """Generates the PIX of a pending order. On failure, the reserved tickets are returned."""
        try:
            data = JuntosSeFazGateway.create_pix(order.total_amount, str(order.uuid))
        except GatewayError:
            OrderService.release_order(order, Order.FAILED)
            raise

        return Payment.objects.create(
            amount=order.total_amount,
            gateway_id=data['id'],
            order=order,
            pix_code=data['pix_code'],
            raw_response=data,
        )

    @classmethod
    def update_pix_payment(cls, payment: Payment, action: str) -> Payment:
        """Approves, cancels, declines or expires a pending payment in the gateway."""
        if payment.status != Payment.PENDING:
            raise PaymentError('Este pagamento já foi finalizado.')

        data = JuntosSeFazGateway.update_pix(payment.gateway_id, action)

        return cls.apply_gateway_response(payment, data)
