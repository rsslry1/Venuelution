import calendar as month_calendar
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import AccountProfile
from accounts.permissions import is_application_administrator, role_required
from equipment.models import Equipment
from notifications.services import notify, notify_users

from .forms import BookingEquipmentFormSet, BookingForm, ReasonForm
from .models import Booking
from .services import release_booking_equipment, reserve_booking_equipment


@login_required
@role_required(AccountProfile.Role.RESIDENT)
def create_booking(request):
    booking = Booking(resident=request.user)
    if request.method == "POST":
        form = BookingForm(request.POST, instance=booking)
        formset = BookingEquipmentFormSet(request.POST, instance=booking)
        if form.is_valid() and formset.is_valid():
            booking = form.save(commit=False)
            booking.resident = request.user
            try:
                with transaction.atomic():
                    booking.full_clean()
                    booking.save()
                    formset.instance = booking
                    formset.save()
            except ValidationError as error:
                form.add_error(None, error)
                return render(
                    request,
                    "bookings/booking_form.html",
                    {"form": form, "formset": formset},
                )
            messages.success(request, "Your booking request was sent for venue review.")
            return redirect("bookings:my_bookings")
    else:
        form = BookingForm(instance=booking)
        formset = BookingEquipmentFormSet(instance=booking)
    return render(
        request, "bookings/booking_form.html", {"form": form, "formset": formset}
    )


@login_required
@role_required(AccountProfile.Role.RESIDENT)
def my_bookings(request):
    return render(
        request,
        "bookings/my_bookings.html",
        {"bookings": request.user.bookings.select_related("venue")},
    )


@login_required
@role_required(AccountProfile.Role.RESIDENT)
def request_cancellation(request, pk):
    booking = get_object_or_404(Booking, pk=pk, resident=request.user)
    if booking.status in {Booking.Status.CANCELLED, Booking.Status.VENUE_REJECTED}:
        messages.error(request, "This booking cannot be cancelled.")
        return redirect("bookings:my_bookings")
    form = ReasonForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking.cancellation_reason = form.cleaned_data["reason"]
        booking.status_before_cancellation = booking.status
        booking.status = Booking.Status.CANCELLATION_REQUESTED
        booking.save()
        notify_users(
            request.user.__class__.objects.filter(
                account_profile__role=AccountProfile.Role.ADMINISTRATOR,
                is_active=True,
            )
            | request.user.__class__.objects.filter(is_superuser=True, is_active=True),
            "Cancellation needs approval",
            f"{request.user.username} requested cancellation of {booking.event_name}.",
            booking,
        )
        messages.success(
            request, "Your cancellation request was sent to the Administrator."
        )
        return redirect("bookings:my_bookings")
    return render(
        request,
        "bookings/reason_form.html",
        {"form": form, "booking": booking, "action": "Request cancellation"},
    )


@login_required
@role_required(AccountProfile.Role.VENUE_ADMIN)
def venue_queue(request):
    bookings = Booking.objects.filter(status=Booking.Status.PENDING).select_related(
        "resident", "venue"
    )
    return render(
        request,
        "bookings/queue.html",
        {
            "bookings": bookings,
            "queue_title": "Venue requests",
            "action_label": "Review venue request",
        },
    )


@login_required
@role_required(AccountProfile.Role.VENUE_ADMIN)
def venue_review(request, pk, decision):
    if decision not in {"approve", "reject"}:
        return redirect("bookings:venue_queue")
    booking = get_object_or_404(Booking, pk=pk, status=Booking.Status.PENDING)
    if decision == "approve":
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        booking.status = (
            Booking.Status.EQUIPMENT_REVIEW
            if booking.equipment_requests.exists()
            else Booking.Status.CONFIRMED
        )
        booking.save()
        messages.success(request, "Venue request approved.")
        return redirect("bookings:venue_queue")
    form = ReasonForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking.status = Booking.Status.VENUE_REJECTED
        booking.rejection_reason = form.cleaned_data["reason"]
        booking.save()
        messages.success(
            request, "Venue request rejected and the resident was notified."
        )
        return redirect("bookings:venue_queue")
    return render(
        request,
        "bookings/reason_form.html",
        {"form": form, "booking": booking, "action": "Reject venue request"},
    )


@login_required
@role_required(AccountProfile.Role.EQUIPMENT_ADMIN)
def equipment_queue(request):
    bookings = Booking.objects.filter(
        status=Booking.Status.EQUIPMENT_REVIEW
    ).select_related("resident", "venue")
    return render(
        request,
        "bookings/queue.html",
        {
            "bookings": bookings,
            "queue_title": "Equipment requests",
            "action_label": "Mark equipment ready",
        },
    )


@login_required
@role_required(AccountProfile.Role.EQUIPMENT_ADMIN)
def mark_equipment_ready(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    booking = get_object_or_404(Booking, pk=pk, status=Booking.Status.EQUIPMENT_REVIEW)
    try:
        reserve_booking_equipment(booking)
        booking.status = Booking.Status.EQUIPMENT_READY
        booking.save()
    except ValidationError as error:
        messages.error(request, str(error))
        return redirect("bookings:equipment_queue")
    messages.success(request, "Equipment marked ready. The resident was notified.")
    return redirect("bookings:equipment_queue")


@login_required
def cancellation_queue(request):
    if not is_application_administrator(request.user):
        return redirect("accounts:dashboard")
    bookings = Booking.objects.filter(
        status=Booking.Status.CANCELLATION_REQUESTED
    ).select_related("resident", "venue")
    return render(
        request,
        "bookings/queue.html",
        {
            "bookings": bookings,
            "queue_title": "Cancellation requests",
            "action_label": "Review cancellation",
        },
    )


@login_required
def review_cancellation(request, pk, decision):
    if not is_application_administrator(request.user):
        return redirect("accounts:dashboard")
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    if decision not in {"approve", "reject"}:
        return redirect("bookings:cancellation_queue")
    booking = get_object_or_404(
        Booking, pk=pk, status=Booking.Status.CANCELLATION_REQUESTED
    )
    booking.cancellation_reviewed_by = request.user
    booking.cancellation_reviewed_at = timezone.now()
    if decision == "approve":
        release_booking_equipment(booking)
        booking.status = Booking.Status.CANCELLED
    else:
        booking.status = booking.status_before_cancellation or Booking.Status.CONFIRMED
    booking.status_before_cancellation = ""
    booking.save()
    messages.success(request, "Cancellation request reviewed.")
    return redirect("bookings:cancellation_queue")


@login_required
def reports(request):
    if not is_application_administrator(request.user):
        return redirect("accounts:dashboard")
    return render(
        request,
        "bookings/reports.html",
        {
            "bookings": Booking.objects.select_related("resident", "venue"),
            "equipment": Equipment.objects.select_related("category"),
        },
    )


@login_required
def calendar_view(request):
    today = timezone.localdate()
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        date(year, month, 1)
    except (TypeError, ValueError):
        year, month = today.year, today.month
    start = date(year, month, 1)
    end = date(year, month, month_calendar.monthrange(year, month)[1])
    bookings = Booking.objects.filter(
        start_at__date__range=(start, end)
    ).select_related("venue", "resident")
    if not request.user.is_superuser:
        role = request.user.account_profile.role
        if role == AccountProfile.Role.RESIDENT:
            bookings = bookings.filter(resident=request.user)
    events_by_day = {}
    for booking in bookings.exclude(
        status__in=[Booking.Status.VENUE_REJECTED, Booking.Status.CANCELLED]
    ):
        events_by_day.setdefault(booking.start_at.day, []).append(booking)
    weeks = []
    for week in month_calendar.Calendar(firstweekday=0).monthdayscalendar(year, month):
        weeks.append(
            [{"number": day, "events": events_by_day.get(day, [])} for day in week]
        )
    previous_month = month - 1 or 12
    previous_year = year - 1 if month == 1 else year
    next_month = 1 if month == 12 else month + 1
    next_year = year + 1 if month == 12 else year
    return render(
        request,
        "bookings/calendar.html",
        {
            "month_name": month_calendar.month_name[month],
            "year": year,
            "weeks": weeks,
            "previous_year": previous_year,
            "previous_month": previous_month,
            "next_year": next_year,
            "next_month": next_month,
        },
    )
