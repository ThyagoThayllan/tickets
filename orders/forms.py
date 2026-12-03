from django.forms import IntegerField
from django.forms import UUIDField

from orders.models import MAX_TICKETS_PER_ORDER
from tickets.forms import BaseForm


class PurchaseForm(BaseForm):
    quantity = IntegerField(
        error_messages={
            'max_value': f'Escolha no máximo {MAX_TICKETS_PER_ORDER} ingressos por pedido.',
            'min_value': 'Escolha ao menos 1 ingresso.',
        },
        label='Quantidade',
        max_value=MAX_TICKETS_PER_ORDER,
        min_value=1,
    )

    ticket_batch_uuid = UUIDField(label='Lote')
