from django.urls import path

from events.views import EventCreate
from events.views import EventDelete
from events.views import EventUpdate
from events.views import ManageEvents
from events.views import TicketBatchCreate
from events.views import TicketBatchDelete
from events.views import TicketBatchUpdate

app_name = 'events'

urlpatterns = [
    path('gerenciar/eventos/', ManageEvents.as_view(), name='manage-list'),
    path('gerenciar/eventos/novo/', EventCreate.as_view(), name='manage-create'),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/editar/',
        EventUpdate.as_view(),
        name='manage-update',
    ),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/excluir/',
        EventDelete.as_view(),
        name='manage-delete',
    ),
    path(
        'gerenciar/eventos/<uuid:event_uuid>/lotes/novo/',
        TicketBatchCreate.as_view(),
        name='manage-batch-create',
    ),
    path(
        'gerenciar/eventos/lotes/<uuid:ticket_batch_uuid>/editar/',
        TicketBatchUpdate.as_view(),
        name='manage-batch-update',
    ),
    path(
        'gerenciar/eventos/lotes/<uuid:ticket_batch_uuid>/excluir/',
        TicketBatchDelete.as_view(),
        name='manage-batch-delete',
    ),
]
