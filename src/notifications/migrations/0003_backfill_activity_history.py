from django.db import migrations


def backfill_notification_history(apps, schema_editor):
    """Preserve the useful audit trail that existed before ActivityLog."""
    Notification = apps.get_model("notifications", "Notification")
    ActivityLog = apps.get_model("notifications", "ActivityLog")
    seen = set()

    for notification in Notification.objects.order_by("created_at"):
        # A single workflow event previously produced one notification for each
        # recipient. Store it once in the shared role-based history.
        key = (notification.booking_id, notification.title, notification.message)
        if key in seen:
            continue
        seen.add(key)
        log = ActivityLog.objects.create(
            booking_id=notification.booking_id,
            action=notification.title,
            description=notification.message,
        )
        ActivityLog.objects.filter(pk=log.pk).update(created_at=notification.created_at)


class Migration(migrations.Migration):
    dependencies = [("notifications", "0002_activitylog")]

    operations = [migrations.RunPython(backfill_notification_history, migrations.RunPython.noop)]
