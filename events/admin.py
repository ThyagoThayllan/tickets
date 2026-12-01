from django.contrib import admin

from .models import Event
from .models import TicketBatch


class TicketBatchInline(admin.TabularInline):
    extra = 1

    model = TicketBatch

    readonly_fields = ['quantity_sold']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    inlines = [TicketBatchInline]

    list_display = ['name', 'venue', 'starts_at', 'is_active']

    list_filter = ['is_active', 'starts_at']

    search_fields = ['name', 'venue']
