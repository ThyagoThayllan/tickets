from django.forms import BooleanField
from django.forms import CharField
from django.forms import DateTimeField
from django.forms import DateTimeInput
from django.forms import ImageField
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
