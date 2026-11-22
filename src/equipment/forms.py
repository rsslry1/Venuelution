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
