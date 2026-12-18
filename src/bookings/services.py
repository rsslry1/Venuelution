from django.core.exceptions import ValidationError
from django.db import DatabaseError, connection, transaction

from equipment.models import Equipment


def reserve_booking_equipment(booking):
    """Reserve requested inventory through the MySQL stored procedure."""
    try:
        with connection.cursor() as cursor:
            cursor.callproc("sp_reserve_booking_equipment", [booking.pk])
    except DatabaseError as error:
        raise ValidationError(str(error)) from error


@transaction.atomic
def release_booking_equipment(booking):
    for request in booking.equipment_requests.filter(returned_at__isnull=True).select_related("equipment"):
        equipment = Equipment.objects.select_for_update().get(pk=request.equipment_id)
        equipment.reserved_quantity = max(
            0, equipment.reserved_quantity - request.quantity
        )
        equipment.save(update_fields=["reserved_quantity"])
