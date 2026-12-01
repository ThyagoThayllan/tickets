from django.conf import settings
from django.core.validators import MaxValueValidator
from django.core.validators import MinValueValidator
from django.db.models import CASCADE
from django.db.models import DecimalField
from django.db.models import ForeignKey
from django.db.models import IntegerField
from django.db.models import PROTECT
from django.db.models import PositiveSmallIntegerField
from django.db.models import Q
from django.db.models.constraints import CheckConstraint

from events.models import TicketBatch
from tickets.models import BaseModel

MAX_TICKETS_PER_ORDER = 10


class Order(BaseModel):
    CANCELED = 1
    EXPIRED = 2
    FAILED = 3
    PAID = 4
    PENDING = 5

    STATUSES = (
        (CANCELED, 'Cancelado'),
        (EXPIRED, 'Expirado'),
        (FAILED, 'Falhou'),
        (PAID, 'Pago'),
        (PENDING, 'Pendente'),
    )

    quantity = PositiveSmallIntegerField(
        'Quantidade',
        validators=[MinValueValidator(1), MaxValueValidator(MAX_TICKETS_PER_ORDER)],
    )

    status = IntegerField('Status', choices=STATUSES, default=PENDING)

    ticket_batch = ForeignKey(
        TicketBatch,
        on_delete=PROTECT,
        related_name='orders',
        verbose_name='Lote',
    )

    total_amount = DecimalField('Valor total', decimal_places=2, max_digits=10)

    # Price frozen at purchase time, so later batch changes don't affect the order
    unit_price = DecimalField('Preço unitário', decimal_places=2, max_digits=8)

    user = ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=PROTECT,
        related_name='orders',
        verbose_name='Usuário',
    )

    class Meta:
        constraints = [
            CheckConstraint(
                condition=Q(quantity__gte=1, quantity__lte=MAX_TICKETS_PER_ORDER),
                name='order_quantity_in_range',
            ),
        ]

        ordering = ['-created_at']

        verbose_name = 'Pedido'

        verbose_name_plural = 'Pedidos'

    def __str__(self):
        return f'Pedido {self.uuid}'


class Ticket(BaseModel):
    """A single admission. The inherited uuid is the ticket code."""

    order = ForeignKey(
        Order,
        on_delete=CASCADE,
        related_name='tickets',
        verbose_name='pedido',
    )

    class Meta:
        ordering = ['created_at']

        verbose_name = 'ingresso'

        verbose_name_plural = 'ingressos'

    def __str__(self):
        return f'Ingresso {self.uuid}'
