from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

from equipment.models import Equipment
from venues.models import Venue


# A scheduled event has passed venue approval and therefore occupies the
# venue. Keeping this definition shared prevents calendar/dashboard drift.
CALENDAR_STATUSES = (
    "venue_approved",
    "equipment_review",
    "equipment_ready",
    "confirmed",
    "cancellation_requested",
)
EQUIPMENT_IN_USE_STATUSES = (
    "equipment_ready",
    "confirmed",
    "cancellation_requested",
)


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending venue review"
        VENUE_APPROVED = "venue_approved", "Venue approved"
        VENUE_REJECTED = "venue_rejected", "Venue rejected"
        EQUIPMENT_REVIEW = "equipment_review", "Equipment review"
        EQUIPMENT_READY = "equipment_ready", "Equipment ready"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLATION_REQUESTED = "cancellation_requested", "Cancellation requested"
        CANCELLED = "cancelled", "Cancelled"

    resident = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings"
    )
    venue = models.ForeignKey(Venue, on_delete=models.PROTECT, related_name="bookings")
    event_name = models.CharField(max_length=200)
    purpose = models.TextField()
    expected_attendees = models.PositiveIntegerField()
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(
        max_length=25, choices=Status.choices, default=Status.PENDING
    )
    rejection_reason = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    status_before_cancellation = models.CharField(
        max_length=25, choices=Status.choices, blank=True
    )
    cancellation_reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviewed_cancellations",
        blank=True,
        null=True,
    )
    cancellation_reviewed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_at"]

    def clean(self):
        if self.start_at and self.end_at and self.end_at <= self.start_at:
            raise ValidationError("The end time must be after the start time.")
        if self.start_at and timezone.localtime(self.start_at).date() < timezone.localdate():
            raise ValidationError("Bookings cannot be scheduled for a past date.")
        if (
            self.venue_id
            and self.expected_attendees
            and self.expected_attendees > self.venue.capacity
        ):
            raise ValidationError("Expected attendees exceed this venue's capacity.")
        if self.venue_id and self.start_at and self.end_at:
            blocking_statuses = [
                self.Status.PENDING,
                self.Status.VENUE_APPROVED,
                self.Status.EQUIPMENT_REVIEW,
                self.Status.EQUIPMENT_READY,
                self.Status.CONFIRMED,
                self.Status.CANCELLATION_REQUESTED,
            ]
            conflicts = Booking.objects.filter(
                venue_id=self.venue_id, status__in=blocking_statuses
            ).filter(start_at__lt=self.end_at, end_at__gt=self.start_at)
            if self.pk:
                conflicts = conflicts.exclude(pk=self.pk)
            if conflicts.exists():
                raise ValidationError(
                    "This venue already has a booking request during that time."
                )

    def __str__(self):
        return f"{self.event_name} ({self.start_at:%d %b %Y})"


class BookingEquipment(models.Model):
    booking = models.ForeignKey(
        Booking, on_delete=models.CASCADE, related_name="equipment_requests"
    )
    equipment = models.ForeignKey(
        Equipment, on_delete=models.PROTECT, related_name="booking_requests"
    )
    quantity = models.PositiveIntegerField()
    returned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["booking", "equipment"], name="unique_booking_equipment"
            )
        ]

    def clean(self):
        if self.equipment_id and self.quantity > self.equipment.available_quantity:
            raise ValidationError(
                "Requested quantity is greater than the currently available equipment."
            )

    def __str__(self):
        return f"{self.quantity} × {self.equipment.name}"
