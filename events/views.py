from typing import Any

from django.contrib import messages
from django.db.models import F
from django.db.models import Min
from django.db.models import ProtectedError
from django.db.models import Q
from django.http import HttpRequest
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.shortcuts import render
from django.utils import timezone
from django.views.generic import TemplateView

from accounts.mixins import StaffRequiredMixin
from events.forms import EventForm
from events.forms import TicketBatchForm
from events.models import Event
from events.models import TicketBatch
from orders.models import MAX_TICKETS_PER_ORDER


def save_event_from_form(data: dict, event: Event | None = None) -> None:
    """Copies the validated form data to the event and saves it, handling the image upload."""
    event = event or Event()

    for field in ['description', 'is_active', 'name', 'starts_at', 'venue']:
        setattr(event, field, data[field])

    image = data['image']

    if image is False:
        # NOTE (@thyago_thayllan): When the "Limpar" checkbox was marked.
        event.image.delete(save=False)
    elif image and image is not event.image:
        # NOTE (@thyago_thayllan): When the submitted image is different from the current image.
        event.image.delete(save=False)
        event.image = image

    event.save()


def save_ticket_batch_from_form(
    data: dict,
    event: Event,
    ticket_batch: TicketBatch | None = None,
) -> None:
    """Copies the validated form data to the ticket batch and saves it."""
    ticket_batch = ticket_batch or TicketBatch(event=event)

    fields_to_update = ['is_active', 'name', 'price', 'quantity_total']

    for field_to_update in fields_to_update:
        setattr(ticket_batch, field_to_update, data[field_to_update])

    # NOTE (@thyago_thayllan): This is done to prevent the "quantity_sold" field being overwritten
    #                          when a sale occurs during this process, on TicketBatch update.
    update_fields = [*fields_to_update, 'updated_at'] if ticket_batch.pk else None

    ticket_batch.save(update_fields=update_fields)


class EventCreate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {'event_form': EventForm()})

    def post(self, request: HttpRequest) -> HttpResponse | HttpResponseRedirect:
        form = EventForm(request.POST, request.FILES)

        if not form.is_valid():
            return render(request, self.template_name, {'event_form': form})

        save_event_from_form(form.cleaned_data)

        messages.success(request, 'Evento criado com sucesso.')

        return redirect('events:manage-events')


class EventDelete(StaffRequiredMixin, TemplateView):
    def get(self, request: HttpRequest, event_uuid) -> HttpResponse:
        return redirect('events:manage-events')

    def post(self, request: HttpRequest, event_uuid) -> HttpResponseRedirect:
        event = get_object_or_404(Event, uuid=event_uuid)

        try:
            event.delete()
        except ProtectedError:
            error_message = (
                'Este evento já tem pedidos e não pode ser excluído. Desmarque "Ativo" para tirá-lo'
                ' do ar.'
            )
            messages.error(request, error_message)
            return redirect('events:event-update', event_uuid=event.uuid)

        if image_name := event.image.name:
            image_storage = event.image.storage
            image_storage.delete(image_name)

        messages.success(request, 'Evento excluído com sucesso.')

        return redirect('events:manage-events')


class EventDetail(TemplateView):
    template_name = 'events/event.html'

    def get(self, request: HttpRequest, event_uuid) -> HttpResponse:
        event = get_object_or_404(
            Event,
            is_active=True,
            starts_at__gte=timezone.now(),
            uuid=event_uuid,
        )

        context = {
            'event': event,
            'max_tickets_per_order': MAX_TICKETS_PER_ORDER,
            'ticket_batches': event.ticket_batches.filter(is_active=True),
        }

        return render(request, self.template_name, context)


class Events(TemplateView):
    template_name = 'events/events.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        # NOTE (@thyago_thayllan): Sold out batches are not considered in the "a partir de" price.
        available_batches = Q(
            ticket_batches__is_active=True,
            ticket_batches__quantity_sold__lt=F('ticket_batches__quantity_total'),
        )

        events = (
            Event.objects.filter(is_active=True, starts_at__gte=timezone.now())
            .annotate(lowest_price=Min('ticket_batches__price', filter=available_batches))
            .order_by('starts_at')
        )

        return render(request, self.template_name, {'events': events})


class EventUpdate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    @staticmethod
    def get_initial_data(event: Event) -> dict:
        return {
            'description': event.description,
            'image': event.image,
            'is_active': event.is_active,
            'name': event.name,
            'starts_at': timezone.localtime(event.starts_at),
            'venue': event.venue,
        }

    def get(self, request: HttpRequest, event_uuid) -> HttpResponse:
        event = get_object_or_404(Event, uuid=event_uuid)

        context = {
            'event': event,
            'event_form': EventForm(initial=self.get_initial_data(event)),
            'ticket_batch_form': TicketBatchForm(),
            'ticket_batch_update_form': TicketBatchForm(auto_id='edit_ticket_batch_%s'),
        }

        return render(request, self.template_name, context)

    def post(self, request: HttpRequest, event_uuid) -> HttpResponse | HttpResponseRedirect:
        event = get_object_or_404(Event, uuid=event_uuid)

        event_form = EventForm(request.POST, request.FILES, initial=self.get_initial_data(event))

        if not event_form.is_valid():
            context = {
                'event': event,
                'event_form': event_form,
                'ticket_batch_form': TicketBatchForm(),
                'ticket_batch_update_form': TicketBatchForm(auto_id='edit_ticket_batch_%s'),
            }

            return render(request, self.template_name, context)

        save_event_from_form(event_form.cleaned_data, event=event)

        messages.success(request, 'Evento atualizado com sucesso.')

        return redirect('events:manage-events')


class ManageEvents(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/manage-events.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        context = {'events': Event.objects.all().order_by('-created_at')}

        return render(request, self.template_name, context)


class TicketBatchCreate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    def get(self, request: HttpRequest, event_uuid) -> HttpResponse:
        return redirect('events:event-update', event_uuid=event_uuid)

    def post(self, request: HttpRequest, event_uuid) -> HttpResponse | HttpResponseRedirect:
        event = get_object_or_404(Event, uuid=event_uuid)

        ticket_batch_form = TicketBatchForm(request.POST, event=event)

        if not ticket_batch_form.is_valid():
            context = {
                'event': event,
                'event_form': EventForm(initial=EventUpdate.get_initial_data(event)),
                'ticket_batch_form': ticket_batch_form,
                'ticket_batch_update_form': TicketBatchForm(auto_id='edit_ticket_batch_%s'),
            }

            return render(request, self.template_name, context)

        save_ticket_batch_from_form(ticket_batch_form.cleaned_data, event)

        messages.success(request, 'Lote criado com sucesso.')

        return redirect('events:event-update', event_uuid=event.uuid)


class TicketBatchDelete(StaffRequiredMixin, TemplateView):
    def get(self, request: HttpRequest, ticket_batch_uuid) -> HttpResponse:
        return redirect('events:manage-events')

    def post(self, request: HttpRequest, ticket_batch_uuid) -> HttpResponseRedirect:
        ticket_batch = get_object_or_404(TicketBatch, uuid=ticket_batch_uuid)

        event_uuid = ticket_batch.event.uuid

        try:
            ticket_batch.delete()
        except ProtectedError:
            error_message = (
                'Este lote já tem pedidos e não pode ser excluído. Desmarque "Ativo" para parar '
                'de vendê-lo.'
            )
            messages.error(request, error_message)
            return redirect('events:event-update', event_uuid=event_uuid)

        messages.success(request, 'Lote excluído com sucesso.')

        return redirect('events:event-update', event_uuid=event_uuid)


class TicketBatchUpdate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    def get(self, request: HttpRequest, ticket_batch_uuid) -> HttpResponse:
        ticket_batch = get_object_or_404(TicketBatch, uuid=ticket_batch_uuid)

        return redirect('events:event-update', event_uuid=ticket_batch.event.uuid)

    def post(self, request: HttpRequest, ticket_batch_uuid) -> HttpResponse | HttpResponseRedirect:
        ticket_batch = get_object_or_404(TicketBatch, uuid=ticket_batch_uuid)

        event = ticket_batch.event

        ticket_batch_update_form = TicketBatchForm(
            request.POST,
            auto_id='edit_ticket_batch_%s',
            event=event,
            ticket_batch=ticket_batch,
        )

        if not ticket_batch_update_form.is_valid():
            context = {
                'event': event,
                'event_form': EventForm(initial=EventUpdate.get_initial_data(event)),
                'ticket_batch_form': TicketBatchForm(),
                'ticket_batch_update_form': ticket_batch_update_form,
                'ticket_batch_update_url': request.path,
            }

            return render(request, self.template_name, context)

        save_ticket_batch_from_form(ticket_batch_update_form.cleaned_data, event, ticket_batch)

        messages.success(request, 'Lote atualizado com sucesso.')

        return redirect('events:event-update', event_uuid=event.uuid)
