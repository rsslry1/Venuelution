from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import AccountProfile
from equipment.models import Equipment, EquipmentCategory
from notifications.models import Notification
from venues.models import Venue

from .models import Booking, BookingEquipment


class BookingWorkflowTests(TransactionTestCase):
    def setUp(self):
        self.resident = User.objects.create_user("resident", password="password123")
        self.venue_admin = User.objects.create_user("venue", password="password123")
        self.venue_admin.account_profile.role = AccountProfile.Role.VENUE_ADMIN
        self.venue_admin.account_profile.save()
        self.equipment_admin = User.objects.create_user("equipment", password="password123")
        self.equipment_admin.account_profile.role = AccountProfile.Role.EQUIPMENT_ADMIN
        self.equipment_admin.account_profile.save()
        self.application_admin = User.objects.create_user(
            "administrator", password="password123"
        )
        self.application_admin.account_profile.role = AccountProfile.Role.ADMINISTRATOR
        self.application_admin.account_profile.save()
        self.venue = Venue.objects.create(name="Cultural Center", capacity=100)
        category = EquipmentCategory.objects.create(name="Audio")
        self.equipment = Equipment.objects.create(
            category=category, name="Speaker", total_quantity=10
        )
        start = timezone.now() + timedelta(days=2)
        self.booking = Booking.objects.create(
            resident=self.resident,
            venue=self.venue,
            event_name="Community event",
            purpose="A community gathering",
            expected_attendees=50,
            start_at=start,
            end_at=start + timedelta(hours=2),
        )
        BookingEquipment.objects.create(
            booking=self.booking, equipment=self.equipment, quantity=3
        )

    def test_resident_can_view_booking_history(self):
        self.client.force_login(self.resident)
        response = self.client.get(reverse("bookings:my_bookings"))
        self.assertContains(response, "Community event")

    def test_venue_approval_requires_post_and_routes_equipment(self):
        self.client.force_login(self.venue_admin)
        url = reverse("bookings:venue_review", args=[self.booking.pk, "approve"])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.EQUIPMENT_REVIEW)

    def test_equipment_reservation_requires_post_and_reserves_stock(self):
        self.booking.status = Booking.Status.EQUIPMENT_REVIEW
        self.booking.save()
        self.client.force_login(self.equipment_admin)
        url = reverse("bookings:equipment_ready", args=[self.booking.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.equipment.refresh_from_db()
        self.assertEqual(self.equipment.reserved_quantity, 3)

    def test_administrator_role_can_access_management_pages(self):
        self.client.force_login(self.application_admin)
        for url_name in (
            "accounts:manage_accounts",
            "venues:manage",
            "equipment:manage",
            "bookings:reports",
            "bookings:cancellation_queue",
        ):
            self.assertEqual(self.client.get(reverse(url_name)).status_code, 200)

    def test_administrator_can_create_an_account(self):
        self.client.force_login(self.application_admin)
        response = self.client.post(
            reverse("accounts:manage_accounts"),
            {
                "action": "create",
                "username": "new-resident",
                "first_name": "New Resident",
                "email": "resident@example.com",
                "role": AccountProfile.Role.RESIDENT,
                "password1": "safe-password-123",
                "password2": "safe-password-123",
            },
        )
        self.assertRedirects(response, reverse("accounts:manage_accounts"))
        created_user = User.objects.get(username="new-resident")
        self.assertTrue(created_user.is_active)
        self.assertEqual(
            created_user.account_profile.role, AccountProfile.Role.RESIDENT
        )

    def test_notifications_reach_roles_and_can_be_marked_read(self):
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.venue_admin, booking=self.booking
            ).exists()
        )
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.application_admin, booking=self.booking
            ).exists()
        )
        self.booking.status = Booking.Status.EQUIPMENT_REVIEW
        self.booking.save()
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.equipment_admin, booking=self.booking
            ).exists()
        )
        notification = Notification.objects.filter(recipient=self.resident).first()
        self.client.force_login(self.resident)
        response = self.client.post(
            reverse("notifications:mark_read", args=[notification.pk])
        )
        self.assertRedirects(response, reverse("notifications:inbox"))
        notification.refresh_from_db()
        self.assertTrue(notification.is_read)

    def test_equipment_administrator_can_open_inventory(self):
        self.client.force_login(self.equipment_admin)
        self.assertEqual(self.client.get(reverse("equipment:inventory")).status_code, 200)

    def test_equipment_queue_shows_requested_equipment_and_quantity(self):
        self.booking.status = Booking.Status.EQUIPMENT_REVIEW
        self.booking.save()
        self.client.force_login(self.equipment_admin)

        response = self.client.get(reverse("bookings:equipment_queue"))

        self.assertContains(response, "Speaker")
        self.assertContains(response, "3")

    def test_calendar_labels_approved_event_on_every_spanned_day(self):
        self.booking.status = Booking.Status.CONFIRMED
        self.booking.save()
        booking_date = timezone.localtime(self.booking.start_at).date()
        self.client.force_login(self.resident)

        response = self.client.get(
            reverse("bookings:calendar"),
            {"year": booking_date.year, "month": booking_date.month},
        )

        self.assertContains(response, "Event:")
        self.assertContains(response, "Community event")
        self.assertContains(response, "Where:")
        self.assertContains(response, "Cultural Center")

    def test_booking_cannot_be_scheduled_for_a_past_date(self):
        start = timezone.now() - timedelta(days=1)
        booking = Booking(
            resident=self.resident,
            venue=self.venue,
            event_name="Past event",
            purpose="This should fail validation.",
            expected_attendees=10,
            start_at=start,
            end_at=start + timedelta(hours=2),
        )

        with self.assertRaises(ValidationError):
            booking.full_clean()
