from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db.models import CASCADE
from django.db.models import DecimalField
from django.db.models import F
from django.db.models import ForeignKey
from django.db.models import ImageField
from django.db.models import PositiveIntegerField
from django.db.models import Q
from django.db.models.constraints import CheckConstraint
from django.db.models.constraints import UniqueConstraint
from django.db.models.fields import BooleanField
from django.db.models.fields import CharField
from django.db.models.fields import DateTimeField
from django.db.models.fields import TextField

from tickets.models import BaseModel


class Event(BaseModel):
    description = TextField('Descrição', blank=True)

    image = ImageField('Imagem', blank=True, upload_to='events/')

    is_active = BooleanField('Ativo', default=True)

    name = CharField('Nome', max_length=150)

    starts_at = DateTimeField('Data e hora')

    venue = CharField('Local', max_length=150)

    class Meta:
        ordering = ['starts_at']

        verbose_name = 'Evento'

        verbose_name_plural = 'Eventos'

    def __str__(self) -> str:
        return f'{self.pk} | {self.name}'


class TicketBatch(BaseModel):
    event = ForeignKey(
        Event,
        on_delete=CASCADE,
        related_name='ticket_batches',
        verbose_name='Evento',
    )

    is_active = BooleanField('Ativo', default=True)

    name = CharField('Nome', max_length=80)

    price = DecimalField(
        'Preço',
        decimal_places=2,
        max_digits=8,
        validators=[MinValueValidator(settings.MIN_TICKET_PRICE)],
    )

    quantity_sold = PositiveIntegerField('Quantidade vendida', default=0)

    quantity_total = PositiveIntegerField('Quantidade total')

    class Meta:
        constraints = [
            UniqueConstraint(
                fields=['event', 'name'],
                name='unique_batch_name_per_event',
                violation_error_message='Já existe um lote com este nome neste evento.',
            ),
            CheckConstraint(
                condition=Q(price__gte=settings.MIN_TICKET_PRICE),
                name='batch_price_gte_min',
                violation_error_message=f'O preço mínimo é de R$ {settings.MIN_TICKET_PRICE}.',
            ),
            CheckConstraint(
                condition=Q(quantity_sold__lte=F('quantity_total')),
                name='batch_sold_lte_total',
                violation_error_message='A quantidade vendida não pode ser maior que a total.',
            ),
        ]

        ordering = ['price']

        verbose_name = 'lote de ingressos'

        verbose_name_plural = 'lotes de ingressos'

    def __str__(self):
        return f'{self.event} - {self.name}'

    @property
    def quantity_available(self):
        return self.quantity_total - self.quantity_sold

    def clean(self):
        if self.quantity_total is not None and self.quantity_total < self.quantity_sold:
            raise ValidationError(
                {
                    'quantity_total': 'A quantidade total não pode ser menor que a já vendida.',
                }
            )
