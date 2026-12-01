from django.db.models import DecimalField
from django.db.models import IntegerField
from django.db.models import JSONField
from django.db.models import OneToOneField
from django.db.models import PROTECT
from django.db.models import CharField
from django.db.models import TextField

from orders.models import Order
from tickets.models import BaseModel


class Payment(BaseModel):
    # Methods
    PIX = 1

    METHODS = ((PIX, 'Pix'),)

    # Statuses
    APPROVED = 1
    CANCELED = 2
    DECLINED = 3
    EXPIRED = 4
    FAILED = 5
    PENDING = 6

    STATUSES = (
        (APPROVED, 'Aprovado'),
        (CANCELED, 'Cancelado'),
        (DECLINED, 'Recusado'),
        (EXPIRED, 'Expirado'),
        (FAILED, 'Falhou'),
        (PENDING, 'Pendente'),
    )

    amount = DecimalField('Valor', decimal_places=2, max_digits=10)

    # Not unique: the simulated sandbox does not guarantee distinct ids
    gateway_id = CharField('ID no gateway', db_index=True, max_length=100)

    method = IntegerField('Método', choices=METHODS, default=PIX)

    order = OneToOneField(
        Order,
        on_delete=PROTECT,
        related_name='payment',
        verbose_name='Pedido',
    )

    pix_code = TextField('Código Pix', blank=True)

    raw_response = JSONField('Resposta do gateway', blank=True, default=dict)

    status = IntegerField('Status', choices=STATUSES, default=PENDING)

    class Meta:
        ordering = ['-created_at']

        verbose_name = 'Pagamento'

        verbose_name_plural = 'Pagamentos'

    def __str__(self):
        return f'Pagamento {self.gateway_id}'
