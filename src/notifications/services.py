from django.conf import settings
from django.core.mail import send_mail

from .models import ActivityLog, Notification


def notify(recipient, title, message, booking=None):
    notification = Notification.objects.create(
        recipient=recipient, title=title, message=message, booking=booking
    )
    if recipient.email:
        send_mail(
            title,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [recipient.email],
            fail_silently=True,
        )
    return notification


def notify_users(users, title, message, booking=None):
    """Create one notification per active recipient without duplicates."""
    for user in users.distinct():
        notify(user, title, message, booking)


def log_activity(actor, action, description, booking=None, equipment=None, scope="booking"):
    """Store an internal audit entry. This never sends email or alerts."""
    return ActivityLog.objects.create(
        actor=actor,
        action=action,
        scope=scope,
        description=description,
        booking=booking,
        equipment=equipment,
    )
