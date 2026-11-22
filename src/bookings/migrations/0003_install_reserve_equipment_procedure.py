from django.db import migrations


CREATE_PROCEDURE = """
CREATE PROCEDURE sp_reserve_booking_equipment(IN p_booking_id BIGINT)
BEGIN
    DECLARE v_booking_status VARCHAR(25);
    DECLARE v_item_count INT DEFAULT 0;
    DECLARE v_unavailable_count INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status INTO v_booking_status
    FROM bookings_booking
    WHERE id = p_booking_id
    FOR UPDATE;

    IF v_booking_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking does not exist.';
    END IF;

    IF v_booking_status <> 'equipment_review' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Booking is not awaiting equipment review.';
    END IF;

    SELECT COUNT(*) INTO v_item_count
    FROM bookings_bookingequipment
    WHERE booking_id = p_booking_id;

    IF v_item_count = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking has no equipment requests.';
    END IF;

    UPDATE equipment_equipment AS equipment
    INNER JOIN bookings_bookingequipment AS request
        ON request.equipment_id = equipment.id
    SET equipment.reserved_quantity = equipment.reserved_quantity
    WHERE request.booking_id = p_booking_id;

    SELECT COUNT(*) INTO v_unavailable_count
    FROM bookings_bookingequipment AS request
    INNER JOIN equipment_equipment AS equipment
        ON equipment.id = request.equipment_id
    WHERE request.booking_id = p_booking_id
      AND request.quantity > (
          equipment.total_quantity - equipment.reserved_quantity - equipment.in_use_quantity
      );

    IF v_unavailable_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'One or more equipment items are no longer available.';
    END IF;

    UPDATE equipment_equipment AS equipment
    INNER JOIN bookings_bookingequipment AS request
        ON request.equipment_id = equipment.id
    SET equipment.reserved_quantity = equipment.reserved_quantity + request.quantity
    WHERE request.booking_id = p_booking_id;

    COMMIT;
END
"""


class Migration(migrations.Migration):
    dependencies = [("bookings", "0002_booking_status_before_cancellation")]

    operations = [
        migrations.RunSQL(
            sql=[
                "DROP PROCEDURE IF EXISTS sp_reserve_booking_equipment",
                CREATE_PROCEDURE,
            ],
            reverse_sql="DROP PROCEDURE IF EXISTS sp_reserve_booking_equipment",
        )
    ]
