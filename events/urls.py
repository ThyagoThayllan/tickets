from django.urls import path

from events.views import EventCreate
from events.views import EventDelete
from events.views import EventUpdate
from events.views import ManageEvents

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
]
