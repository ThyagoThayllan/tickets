from django.contrib import admin

from tickets.admin import ReadOnlyAdminMixin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ['id', 'order', 'amount', 'method', 'status', 'gateway_id', 'created_at']

    list_filter = ['status', 'method', 'created_at']

    list_select_related = ['order']

    readonly_fields = ['uuid', 'created_at', 'updated_at']

    search_fields = ['uuid', 'gateway_id', 'order__uuid']
