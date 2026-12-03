from django.urls import path

from events.views import EventCreate
from events.views import Events
from events.views import EventDelete
from events.views import EventDetail
from events.views import EventUpdate
from events.views import ManageEvents
from events.views import TicketBatchCreate
from events.views import TicketBatchDelete
from events.views import TicketBatchUpdate

app_name = 'events'

urlpatterns = [
    path('', Events.as_view(), name='events'),
    path('eventos/<uuid:event_uuid>/', EventDetail.as_view(), name='event'),
    path('gerenciar/eventos/', ManageEvents.as_view(), name='manage-events'),
    path('gerenciar/eventos/novo/', EventCreate.as_view(), name='event-create'),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/editar/',
        EventUpdate.as_view(),
        name='event-update',
    ),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/excluir/',
        EventDelete.as_view(),
        name='event-delete',
    ),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/lotes/novo/',
        TicketBatchCreate.as_view(),
        name='ticket-batch-create',
    ),
    path(
        'gerenciar/eventos/lotes/<uuid:ticket_batch_uuid>/editar/',
        TicketBatchUpdate.as_view(),
        name='ticket-batch-update',
    ),
    path(
        'gerenciar/eventos/lotes/<uuid:ticket_batch_uuid>/excluir/',
        TicketBatchDelete.as_view(),
        name='ticket-batch-delete',
    ),
]
