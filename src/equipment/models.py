from django.core.exceptions import ValidationError
from django.db import models


class EquipmentCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "equipment categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Equipment(models.Model):
    category = models.ForeignKey(
        EquipmentCategory, on_delete=models.PROTECT, related_name="equipment"
    )
    name = models.CharField(max_length=150, unique=True)
    image = models.FileField(upload_to="equipment/", blank=True, null=True)
    total_quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    in_use_quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    @property
    def available_quantity(self):
        return self.total_quantity - self.reserved_quantity - self.in_use_quantity

    def clean(self):
        if self.reserved_quantity + self.in_use_quantity > self.total_quantity:
            raise ValidationError(
                "Reserved and in-use quantities cannot exceed the total quantity."
            )

    def __str__(self):
        return self.name
