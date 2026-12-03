from django.conf import settings
from django.core.exceptions import ValidationError
from django.forms import BooleanField
from django.forms import CharField
from django.forms import DateTimeField
from django.forms import DateTimeInput
from django.forms import DecimalField
from django.forms import ImageField
from django.forms import IntegerField
from django.forms import Textarea

from tickets.forms import BaseForm

DATETIME_LOCAL_FORMAT = '%Y-%m-%dT%H:%M'


class EventForm(BaseForm):
    description = CharField(
        label='Descrição',
        required=False,
        widget=Textarea(attrs={'rows': 4}),
    )

    image = ImageField(
        help_text='Opcional. Envie uma imagem nos formatos JPG, PNG ou WebP.',
        label='Imagem',
        required=False,
    )

    is_active = BooleanField(
        help_text='Eventos inativos não aparecem para os compradores.',
        initial=True,
        label='Ativo',
        required=False,
    )

    name = CharField(label='Nome', max_length=150)

    starts_at = DateTimeField(
        input_formats=[DATETIME_LOCAL_FORMAT],
        label='Data e hora',
        widget=DateTimeInput(attrs={'type': 'datetime-local'}, format=DATETIME_LOCAL_FORMAT),
    )

    venue = CharField(label='Local', max_length=150)


class TicketBatchForm(BaseForm):
    is_active = BooleanField(
        help_text='Lotes inativos não são oferecidos aos compradores.',
        initial=True,
        label='Ativo',
        required=False,
    )

    name = CharField(label='Nome', max_length=80)

    price = DecimalField(
        decimal_places=2,
        error_messages={'min_value': f'O preço mínimo é de R$ {settings.MIN_TICKET_PRICE}.'},
        label='Preço (R$)',
        max_digits=8,
        min_value=settings.MIN_TICKET_PRICE,
    )

    quantity_total = IntegerField(label='Quantidade total', min_value=1)

    def __init__(self, *args, **kwargs):
        self.event = kwargs.pop('event', None)

        self.ticket_batch = kwargs.pop('ticket_batch', None)

        # NOTE (@thyago_thayllan): The modal shares the page with the event form, so the ids need a
        #                          prefix to not repeat "id_name" and "id_is_active".
        kwargs.setdefault('auto_id', 'ticket_batch_%s')

        super().__init__(*args, **kwargs)

    def clean_name(self):
        ticket_batch_pk = self.ticket_batch.pk if self.ticket_batch else None

        name = self.cleaned_data['name']

        has_ticket_batch_with_same_name = (
            self.event.ticket_batches.filter(name=name).exclude(pk=ticket_batch_pk).exists()
        )

        if has_ticket_batch_with_same_name:
            raise ValidationError('Já existe um lote com este nome neste evento.')

        return name

    def clean_quantity_total(self):
        quantity_total = self.cleaned_data['quantity_total']

        if self.ticket_batch and quantity_total < self.ticket_batch.quantity_sold:
            raise ValidationError(
                f'Este lote já vendeu {self.ticket_batch.quantity_sold} ingressos. A quantidade '
                'total não pode ser menor que isso.'
            )

        return quantity_total
