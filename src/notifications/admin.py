from django.contrib import admin
from .models import ActivityLog, Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "recipient", "booking", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("title", "recipient__username")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("action", "actor", "booking", "equipment", "created_at")
    list_filter = ("action",)
    search_fields = ("description", "actor__username", "booking__event_name")
