from django.contrib import admin

from .models import Booking, BookingEquipment


class BookingEquipmentInline(admin.TabularInline):
    model = BookingEquipment
    extra = 0


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("event_name", "resident", "venue", "start_at", "status")
    list_filter = ("status", "venue")
    search_fields = ("event_name", "resident__username", "venue__name")
    readonly_fields = ("created_at", "updated_at", "cancellation_reviewed_at")
    inlines = (BookingEquipmentInline,)
