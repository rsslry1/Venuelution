from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from accounts.models import AccountProfile
from bookings.models import Booking

from .services import notify, notify_users


@receiver(pre_save, sender=Booking)
def remember_booking_status(sender, instance, **kwargs):
    instance._previous_status = None
    if instance.pk:
        instance._previous_status = (
            sender.objects.filter(pk=instance.pk)
            .values_list("status", flat=True)
            .first()
        )


@receiver(post_save, sender=Booking)
def create_booking_notification(sender, instance, created, **kwargs):
    if created:
        notify(
            instance.resident,
            "Booking request received",
            f"Your request for {instance.event_name} is pending venue review.",
            instance,
        )
        notify_users(
            instance.resident.__class__.objects.filter(
                account_profile__role__in=[
                    AccountProfile.Role.VENUE_ADMIN,
                    AccountProfile.Role.ADMINISTRATOR,
                ],
                is_active=True,
            ),
            "New venue booking request",
            f"{instance.resident.username} requested {instance.venue.name} for {instance.event_name}.",
            instance,
        )
    elif instance._previous_status and instance._previous_status != instance.status:
        notify(
            instance.resident,
            "Booking update",
            f"{instance.event_name}: {instance.get_status_display()}.",
            instance,
        )
        if instance.status == Booking.Status.EQUIPMENT_REVIEW:
            notify_users(
                instance.resident.__class__.objects.filter(
                    account_profile__role__in=[
                        AccountProfile.Role.EQUIPMENT_ADMIN,
                        AccountProfile.Role.ADMINISTRATOR,
                    ],
                    is_active=True,
                ),
                "Equipment preparation needed",
                f"Prepare equipment for {instance.event_name} at {instance.venue.name}.",
                instance,
            )
