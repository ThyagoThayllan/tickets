from django.contrib import admin

from tickets.admin import ReadOnlyAdminMixin
from .models import Order
from .models import Ticket


class TicketInline(ReadOnlyAdminMixin, admin.TabularInline):
    fields = ['uuid', 'created_at']

    model = Ticket

    readonly_fields = ['uuid', 'created_at']


@admin.register(Order)
class OrderAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    inlines = [TicketInline]

    list_display = ['id', 'user', 'ticket_batch', 'quantity', 'total_amount', 'status', 'created_at']

    list_filter = ['status', 'created_at']

    list_select_related = ['user', 'ticket_batch__event']

    readonly_fields = ['uuid', 'created_at', 'updated_at']

    search_fields = ['uuid', 'user__username', 'user__email']


@admin.register(Ticket)
class TicketAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ['uuid', 'order', 'created_at']

    list_filter = ['created_at']

    list_select_related = ['order']

    readonly_fields = ['uuid', 'created_at', 'updated_at']

    search_fields = ['uuid', 'order__uuid', 'order__user__username']
