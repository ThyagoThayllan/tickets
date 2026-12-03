from django.db import transaction
from django.utils import timezone

from events.models import TicketBatch
from orders.exceptions import OrderError
from orders.models import MAX_TICKETS_PER_ORDER
from orders.models import Order
from orders.models import Ticket


class OrderService:
    """Business rules of an order: stock reservation, payment confirmation and release."""

    RELEASE_STATUSES = (Order.CANCELED, Order.EXPIRED, Order.FAILED)

    @staticmethod
    def _get_order_for_update(order_pk: int) -> Order:
        return Order.objects.select_for_update().get(pk=order_pk)

    @staticmethod
    def _get_ticket_batch_for_update(ticket_batch_pk: int) -> TicketBatch:
        return (
            TicketBatch.objects.select_for_update(of=('self',))
            .select_related('event')
            .get(pk=ticket_batch_pk)
        )

    @classmethod
    @transaction.atomic
    def create_order(cls, user, ticket_batch: TicketBatch, quantity: int) -> Order:
        """Creates a pending order and reserves its tickets in the batch."""
        if not 1 <= quantity <= MAX_TICKETS_PER_ORDER:
            raise OrderError(f'Escolha de 1 a {MAX_TICKETS_PER_ORDER} ingressos por pedido.')

        # Read again with the lock: the received instance may have an outdated stock
        ticket_batch = cls._get_ticket_batch_for_update(ticket_batch.pk)

        event = ticket_batch.event

        if not ticket_batch.is_active or not event.is_active or event.starts_at < timezone.now():
            raise OrderError('Este ingresso não está mais à venda.')

        if quantity > ticket_batch.quantity_available:
            raise OrderError('Não há ingressos suficientes neste lote.')

        ticket_batch.quantity_sold += quantity
        ticket_batch.save()

        ticket_patch_price = ticket_batch.price

        return Order.objects.create(
            quantity=quantity,
            ticket_batch=ticket_batch,
            total_amount=ticket_patch_price * quantity,
            unit_price=ticket_patch_price,
            user=user,
        )

    @classmethod
    @transaction.atomic
    def mark_order_paid(cls, order: Order) -> Order:
        """Confirms the payment of a pending order and issues its tickets."""
        order = cls._get_order_for_update(order.pk)

        if order.status == Order.PAID:
            return order

        if order.status != Order.PENDING:
            raise OrderError('Somente um pedido pendente pode ser pago.')

        order.status = Order.PAID
        order.save()

        Ticket.objects.bulk_create([Ticket(order=order) for _ in range(order.quantity)])

        return order

    @classmethod
    @transaction.atomic
    def release_order(cls, order: Order, status: int) -> Order:
        """Ends a pending order without payment and returns its tickets to the batch."""
        if status not in cls.RELEASE_STATUSES:
            raise ValueError(f'Invalid status to release an order: {status}')

        order = cls._get_order_for_update(order.pk)

        if order.status == status:
            return order

        if order.status != Order.PENDING:
            raise OrderError('Somente um pedido pendente pode ser encerrado.')

        ticket_batch = cls._get_ticket_batch_for_update(order.ticket_batch_id)
        ticket_batch.quantity_sold -= order.quantity
        ticket_batch.save()

        order.status = status
        order.save()

        return order
