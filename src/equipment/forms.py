from django import forms

from .models import Equipment, EquipmentCategory


class EquipmentCategoryForm(forms.ModelForm):
    class Meta:
        model = EquipmentCategory
        fields = ("name",)


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ("category", "name", "image", "total_quantity", "is_active")


class EquipmentInventoryForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ("total_quantity", "in_use_quantity", "is_active")
        labels = {"in_use_quantity": "Manual items currently in use"}
        help_texts = {
            "in_use_quantity": (
                "Use this for items checked out outside a scheduled event. "
                "Equipment allocated to events happening today is added "
                "automatically on the dashboard."
            )
        }
