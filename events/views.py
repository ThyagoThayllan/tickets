from django.contrib import messages
from django.db.models import ProtectedError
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
from events.models import Event


def save_event_from_form(cleaned_data: dict, event: Event | None = None) -> None:
    """Copies the validated form data to the event and saves it, handling the image upload."""
    event = event or Event()

    for field in ['description', 'is_active', 'name', 'starts_at', 'venue']:
        setattr(event, field, cleaned_data[field])

    image = cleaned_data['image']

    if image is False:
        # NOTE (@thyago_thayllan): When the "Limpar" checkbox was marked.
        event.image.delete(save=False)
    elif image and image is not event.image:
        # NOTE (@thyago_thayllan): When the submitted image is different from the current image.
        event.image.delete(save=False)
        event.image = image

    event.save()


class EventCreate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {'form': EventForm()})

    def post(self, request: HttpRequest) -> HttpResponse | HttpResponseRedirect:
        form = EventForm(request.POST, request.FILES)

        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        save_event_from_form(form.cleaned_data)

        messages.success(request, 'Evento criado com sucesso.')

        return redirect('events:manage-list')


class EventDelete(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/confirm_delete.html'

    def get(self, request: HttpRequest, event_uuid) -> HttpResponse:
        event = get_object_or_404(Event, uuid=event_uuid)

        return render(request, self.template_name, {'event': event})

    def post(self, request: HttpRequest, event_uuid) -> HttpResponseRedirect:
        event = get_object_or_404(Event, uuid=event_uuid)

        try:
            event.delete()
        except ProtectedError:
            error_message = (
                'Este evento já tem pedidos e não pode ser excluído. Desmarque "Ativo" para tirá-lo'
                'do ar.'
            )
            messages.error(request, error_message)
            return redirect('events:manage-update', event_uuid=event.uuid)

        if image_name := event.image.name:
            image_storage = event.image.storage
            image_storage.delete(image_name)

        messages.success(request, 'Evento excluído com sucesso.')

        return redirect('events:manage-list')


class EventUpdate(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/event-form.html'

    @staticmethod
    def _get_initial_data(event: Event) -> dict:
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

        form = EventForm(initial=self._get_initial_data(event))

        return render(request, self.template_name, {'form': form, 'event': event})

    def post(self, request: HttpRequest, event_uuid) -> HttpResponse | HttpResponseRedirect:
        event = get_object_or_404(Event, uuid=event_uuid)

        form = EventForm(request.POST, request.FILES, initial=self._get_initial_data(event))

        if not form.is_valid():
            return render(request, self.template_name, {'form': form, 'event': event})

        save_event_from_form(form.cleaned_data, event=event)

        messages.success(request, 'Evento atualizado com sucesso.')

        return redirect('events:manage-list')


class ManageEvents(StaffRequiredMixin, TemplateView):
    template_name = 'events/management/manage-events.html'

    def get(self, request: HttpRequest) -> HttpResponse:
        context = {'events': Event.objects.all().order_by('-created_at')}

        return render(request, self.template_name, context)
