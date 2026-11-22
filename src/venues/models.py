from django.db import models


class Venue(models.Model):
    name = models.CharField(max_length=150, unique=True)
    capacity = models.PositiveIntegerField()
    image = models.FileField(upload_to="venues/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
