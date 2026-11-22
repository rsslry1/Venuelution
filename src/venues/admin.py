from django.contrib import admin
from .models import Venue


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("name", "capacity", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
