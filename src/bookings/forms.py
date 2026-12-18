from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory
from django.utils import timezone

from equipment.models import Equipment

from .models import Booking, BookingEquipment


class EquipmentChoiceField(forms.ModelChoiceField):
    """Show current stock directly in the equipment picker."""

    def label_from_instance(self, equipment):
        return f"{equipment.name} ({equipment.available_quantity} available)"


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = (
            "venue",
            "event_name",
            "purpose",
            "expected_attendees",
            "start_at",
            "end_at",
        )
        widgets = {
            "purpose": forms.Textarea(attrs={"rows": 4}),
            "start_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["venue"].queryset = self.fields["venue"].queryset.filter(
            is_active=True
        )
        # ``datetime-local`` accepts a date-only minimum as the start of that day.
        self.fields["start_at"].widget.attrs["min"] = timezone.localdate().isoformat()
        self.fields["end_at"].widget.attrs["min"] = timezone.localdate().isoformat()


class BookingEquipmentForm(forms.ModelForm):
    class Meta:
        model = BookingEquipment
        fields = ("equipment", "quantity")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        equipment_field = EquipmentChoiceField(
            queryset=Equipment.objects.filter(is_active=True),
            required=False,
            label=self.fields["equipment"].label,
        )
        self.fields["equipment"] = equipment_field


class RequiredEquipmentFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        chosen = set()
        for form in self.forms:
            if not hasattr(form, "cleaned_data") or form.cleaned_data.get("DELETE"):
                continue
            equipment = form.cleaned_data.get("equipment")
            if equipment:
                if equipment.pk in chosen:
                    raise forms.ValidationError(
                        "Each equipment item can only be requested once."
                    )
                chosen.add(equipment.pk)


BookingEquipmentFormSet = inlineformset_factory(
    Booking,
    BookingEquipment,
    form=BookingEquipmentForm,
    formset=RequiredEquipmentFormSet,
    extra=1,
    can_delete=True,
)


class ReasonForm(forms.Form):
    reason = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), max_length=2000)
