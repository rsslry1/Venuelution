from django.contrib import admin
from .models import Equipment, EquipmentCategory


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "available_quantity",
        "reserved_quantity",
        "in_use_quantity",
        "is_active",
    )
    list_filter = ("category", "is_active")
    search_fields = ("name",)
