from datetime import datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bookings.models import (
    Booking,
    BookingEquipment,
    CALENDAR_STATUSES,
    EQUIPMENT_IN_USE_STATUSES,
)
from equipment.models import Equipment
from venues.models import Venue

from .forms import AccountEditForm, AccountProvisionForm, SignUpForm
from .models import AccountProfile
from .pagination import PAGE_SIZE_OPTIONS, paginate
from .permissions import is_application_administrator


class LoginPageView(LoginView):
    template_name = "accounts/login.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["login_form"] = context["form"]
        context["signup_form"] = SignUpForm()
        context["active_form"] = "login"
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        session_age = 14 * 24 * 60 * 60 if self.request.POST.get("remember") else 0
        self.request.session.set_expiry(session_age)
        return response


def signup_view(request):
    form = SignUpForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        user.is_active = False
        user.save(update_fields=["is_active"])
        messages.success(
            request,
            "Your account was created and is waiting for Administrator activation.",
        )
        return redirect("accounts:login")

    return render(
        request,
        "accounts/login.html",
        {
            "login_form": AuthenticationForm(),
            "signup_form": form,
            "active_form": "signup",
        },
    )


@login_required
def dashboard_view(request):
    return render(request, "accounts/dashboard.html", dashboard_context(request.user))


@login_required
def manage_accounts(request):
    if not is_application_administrator(request.user):
        return redirect("accounts:dashboard")

    form = AccountProvisionForm(request.POST or None)
    if (
        request.method == "POST"
        and request.POST.get("action") == "create"
        and form.is_valid()
    ):
        form.save()
        messages.success(request, "Account created and activated.")
        return redirect("accounts:manage_accounts")

    users, page_size = paginate(
        request, User.objects.select_related("account_profile").order_by("-date_joined")
    )
    return render(
        request,
        "accounts/manage_accounts.html",
        {"form": form, "users": users, "roles": AccountProfile.Role,
         "page_obj": users, "page_size": page_size, "page_size_options": PAGE_SIZE_OPTIONS},
    )


@login_required
def update_account(request, pk):
    if not is_application_administrator(request.user) or request.method != "POST":
        return redirect("accounts:dashboard")

    user = get_object_or_404(User.objects.select_related("account_profile"), pk=pk)
    action = request.POST.get("action")

    if user == request.user:
        messages.error(
            request, "You cannot change your own Administrator account here."
        )
    elif action == "activate":
        user.is_active = True
        user.save(update_fields=["is_active"])
        messages.success(request, f"{user.username} is now active.")
    elif action == "deactivate":
        user.is_active = False
        user.save(update_fields=["is_active"])
        messages.success(request, f"{user.username} is now inactive.")
    elif action == "role" and not user.is_superuser:
        allowed_roles = {
            AccountProfile.Role.ADMINISTRATOR,
            AccountProfile.Role.RESIDENT,
            AccountProfile.Role.VENUE_ADMIN,
            AccountProfile.Role.EQUIPMENT_ADMIN,
        }
        role = request.POST.get("role")
        if role in allowed_roles:
            user.account_profile.role = role
            user.account_profile.save(update_fields=["role"])
            messages.success(request, f"{user.username}'s role was updated.")

    return redirect("accounts:manage_accounts")


@login_required
def edit_account(request, pk):
    if not is_application_administrator(request.user):
        return redirect("accounts:dashboard")

    user = get_object_or_404(User.objects.select_related("account_profile"), pk=pk)
    form = AccountEditForm(request.POST or None, instance=user)

    # A profile role is an application permission.  Superuser access must stay
    # distinct, and an administrator may not lock themselves out of this page.
    protected_access = user.is_superuser or user == request.user
    if protected_access:
        form.fields["role"].disabled = True
        form.fields["is_active"].disabled = True

    if request.method == "POST" and form.is_valid():
        form.save()
        if user == request.user and form.cleaned_data.get("password1"):
            update_session_auth_hash(request, user)
        messages.success(request, f"Details for {user.username} were updated.")
        return redirect("accounts:manage_accounts")

    return render(
        request,
        "accounts/edit_account.html",
        {"form": form, "account_user": user, "protected_access": protected_access},
    )


def dashboard_context(user):
    role = {
        AccountProfile.Role.ADMINISTRATOR: "admin",
        AccountProfile.Role.VENUE_ADMIN: "venue",
        AccountProfile.Role.EQUIPMENT_ADMIN: "equipment",
    }.get(user.account_profile.role, "resident")

    if role == "resident":
        return resident_dashboard_context(user)

    role_context = {
        "admin": {
            "role_name": "Administrator",
            "dashboard_title": "Administrator overview",
            "primary_nav": "Booking requests",
            "secondary_nav": "Venue & equipment",
            "subheading": "Here is the operational picture across your spaces today.",
            "action_label": "Review requests",
            "queue_title": "Requests needing review",
            "activity_title": "Booking activity",
        },
        "venue": {
            "role_name": "Venue Admin",
            "dashboard_title": "Venue administration",
            "primary_nav": "Booking requests",
            "secondary_nav": "Venues",
            "subheading": "A clear view of venue requests and today's scheduled events.",
            "action_label": "Review requests",
            "queue_title": "Venue requests to review",
            "activity_title": "Venue occupancy",
        },
        "equipment": {
            "role_name": "Equipment Admin",
            "dashboard_title": "Equipment administration",
            "primary_nav": "Equipment requests",
            "secondary_nav": "Inventory",
            "subheading": "Focus on what needs to be prepared, allocated, and returned.",
            "action_label": "Prepare equipment",
            "queue_title": "Equipment to prepare",
            "activity_title": "Equipment allocation",
        },
    }
    context = {"greeting": "Good morning", "role_key": role}
    context.update(role_context[role])
    return dashboard_live_data(user, role, context)


def resident_dashboard_context(user):
    context = {
        "role_key": "resident",
        "role_name": "Resident",
        "dashboard_title": "Resident overview",
        "greeting": "Good morning",
        "primary_nav": "My bookings",
        "secondary_nav": "Available venues",
        "subheading": "Manage your requests and see what is happening at our community spaces.",
        "action_label": "New booking",
        "queue_title": "Your upcoming bookings",
        "activity_title": "Venue availability",
    }
    return dashboard_live_data(user, "resident", context)


def dashboard_live_data(user, role, context):
    today = timezone.localdate()
    now = timezone.now()
    inactive_statuses = [Booking.Status.VENUE_REJECTED, Booking.Status.CANCELLED]
    active_statuses = [
        status
        for status, _ in Booking.Status.choices
        if status not in inactive_statuses
    ]
    bookings = Booking.objects.select_related("resident", "venue")
    role_bookings = bookings.filter(resident=user) if role == "resident" else bookings

    # Use the same overlap and approval rule as Calendar for every role.
    # The schedule is operational (all venue commitments), not a request list.
    today_bookings = scheduled_bookings_on(today)
    upcoming_bookings = role_bookings.filter(start_at__gte=now).exclude(
        status__in=inactive_statuses
    )
    inventory = Equipment.objects.filter(is_active=True)
    inventory_totals = inventory.aggregate(
        total=Sum("total_quantity"),
        reserved=Sum("reserved_quantity"),
        in_use=Sum("in_use_quantity"),
    )
    available_equipment = sum(item.available_quantity for item in inventory)
    scheduled_equipment_in_use = equipment_in_use_on(today)

    queue = set_dashboard_metrics(
        context,
        role,
        bookings,
        role_bookings,
        today_bookings,
        upcoming_bookings,
        inventory_totals,
        available_equipment,
        scheduled_equipment_in_use,
    )
    set_dashboard_requests(context, queue)
    set_dashboard_schedule(context, today_bookings)
    set_dashboard_chart(context, role, today)

    upcoming_count = upcoming_bookings.count()
    context.update(
        {
            "insight": f"{upcoming_count} active booking{'s' if upcoming_count != 1 else ''} are scheduled from today onward.",
            "today_day": today.day,
            "today_weekday": today.strftime("%A"),
            "today_month_year": today.strftime("%B %Y"),
            "today_label": today.strftime("%A, %d %B"),
            "unread_notification_count": user.notifications.filter(is_read=False).count(),
        }
    )
    return context


def set_dashboard_metrics(
    context,
    role,
    bookings,
    role_bookings,
    today_bookings,
    upcoming_bookings,
    inventory_totals,
    available_equipment,
    scheduled_equipment_in_use,
):
    pending_count = bookings.filter(status=Booking.Status.PENDING).count()
    reserved_count = inventory_totals["reserved"] or 0
    manual_in_use_count = inventory_totals["in_use"] or 0
    # in_use_quantity remains editable for unassigned/manual use. Booked
    # equipment is added live as soon as its event day arrives.
    in_use_count = manual_in_use_count + scheduled_equipment_in_use

    if role == "admin":
        context["metrics"] = [
            {
                "label": "Pending requests",
                "value": pending_count,
                "detail": "Awaiting venue review",
                "trend": f"{today_bookings.count()} today",
            },
            {
                "label": "Active bookings",
                "value": bookings.exclude(
                    status__in=[Booking.Status.VENUE_REJECTED, Booking.Status.CANCELLED]
                ).count(),
                "detail": "Not rejected or cancelled",
                "trend": f"{upcoming_bookings.count()} upcoming",
            },
            {
                "label": "Equipment in use",
                "value": in_use_count,
                "detail": f"{scheduled_equipment_in_use} assigned to today's events",
                "trend": f"{available_equipment} available",
            },
        ]
        return bookings.filter(
            status__in=[Booking.Status.PENDING, Booking.Status.CANCELLATION_REQUESTED]
        )

    if role == "venue":
        context["metrics"] = [
            {
                "label": "For approval",
                "value": pending_count,
                "detail": "Venue requests",
                "trend": f"{today_bookings.count()} today",
            },
            {
                "label": "Today's events",
                "value": today_bookings.count(),
                "detail": "Scheduled at active venues",
                "trend": f"{upcoming_bookings.count()} upcoming",
            },
            {
                "label": "Active venues",
                "value": Venue.objects.filter(is_active=True).count(),
                "detail": "Available for booking",
                "trend": "Live",
            },
        ]
        return bookings.filter(status=Booking.Status.PENDING)

    if role == "equipment":
        context["metrics"] = [
            {
                "label": "To prepare",
                "value": bookings.filter(
                    status=Booking.Status.EQUIPMENT_REVIEW
                ).count(),
                "detail": "Equipment requests",
                "trend": f"{today_bookings.count()} today",
            },
            {
                "label": "Reserved items",
                "value": reserved_count,
                "detail": "Allocated to bookings",
                "trend": f"{available_equipment} available",
            },
            {
                "label": "Items in use",
                "value": in_use_count,
                "detail": f"{scheduled_equipment_in_use} assigned to today's events",
                "trend": "Live schedule",
            },
        ]
        return bookings.filter(status=Booking.Status.EQUIPMENT_REVIEW)

    context["metrics"] = [
        {
            "label": "Active bookings",
            "value": role_bookings.exclude(
                status__in=[Booking.Status.VENUE_REJECTED, Booking.Status.CANCELLED]
            ).count(),
            "detail": "Your requests and bookings",
            "trend": f"{upcoming_bookings.count()} upcoming",
        },
        {
            "label": "Available venues",
            "value": Venue.objects.filter(is_active=True).count(),
            "detail": "Currently active",
            "trend": "Live",
        },
        {
            "label": "Equipment requests",
            "value": role_bookings.exclude(equipment_requests=None).count(),
            "detail": "Requests with equipment",
            "trend": "Live",
        },
    ]
    return upcoming_bookings


def set_dashboard_requests(context, queue):
    status_classes = {
        Booking.Status.PENDING: "new",
        Booking.Status.VENUE_REJECTED: "urgent",
        Booking.Status.CANCELLATION_REQUESTED: "review",
        Booking.Status.EQUIPMENT_REVIEW: "review",
        Booking.Status.EQUIPMENT_READY: "equipment",
        Booking.Status.CONFIRMED: "new",
        Booking.Status.CANCELLED: "urgent",
    }
    context["requests"] = [
        {
            "day": booking.start_at.strftime("%d"),
            "month": booking.start_at.strftime("%b").upper(),
            "title": booking.event_name,
            "meta": f"{booking.venue.name} · {booking.expected_attendees} guests",
            "status": booking.get_status_display(),
            "status_class": status_classes.get(booking.status, "equipment"),
        }
        for booking in queue.order_by("start_at")[:3]
    ] or [
        {
            "day": "-",
            "month": "",
            "title": "No requests to show",
            "meta": "New requests will appear here.",
            "status": "Clear",
            "status_class": "new",
        }
    ]


def set_dashboard_schedule(context, today_bookings):
    context["schedule"] = [
        {
            "time": booking.start_at.strftime("%H:%M"),
            "title": booking.event_name,
            "place": booking.venue.name,
            "dot": "green" if index == 0 else "gold" if index == 1 else "soft",
        }
        for index, booking in enumerate(today_bookings.order_by("start_at")[:3])
    ] or [{"time": "—", "title": "No events scheduled", "place": "", "dot": "soft"}]


def day_bounds(day):
    start = timezone.make_aware(datetime.combine(day, time.min))
    return start, start + timedelta(days=1)


def scheduled_bookings_on(day):
    """Calendar-visible bookings which overlap a local calendar day."""
    start, end = day_bounds(day)
    return Booking.objects.filter(
        start_at__lt=end, end_at__gt=start, status__in=CALENDAR_STATUSES
    ).select_related("venue", "resident")


def equipment_in_use_on(day):
    """Booked equipment automatically in use when its event is happening."""
    start, end = day_bounds(day)
    return (
        BookingEquipment.objects.filter(
            booking__start_at__lt=end,
            booking__end_at__gt=start,
            booking__status__in=EQUIPMENT_IN_USE_STATUSES,
            returned_at__isnull=True,
        ).aggregate(total=Sum("quantity"))["total"]
        or 0
    )


def set_dashboard_chart(context, role, today):
    dates = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    active_venues = Venue.objects.filter(is_active=True).count()
    total_equipment = Equipment.objects.filter(is_active=True).aggregate(
        total=Sum("total_quantity")
    )["total"] or 0

    values = []
    for day in dates:
        scheduled = scheduled_bookings_on(day)
        if role == "venue":
            occupied = scheduled.values("venue_id").distinct().count()
            value = round(100 * occupied / active_venues) if active_venues else 0
        elif role == "equipment":
            allocated = equipment_in_use_on(day)
            value = round(100 * allocated / total_equipment) if total_equipment else 0
        elif role == "resident":
            occupied = scheduled.values("venue_id").distinct().count()
            value = round(100 * max(active_venues - occupied, 0) / active_venues) if active_venues else 0
        else:
            value = scheduled.count()
        values.append(value)

    chart_max = 100 if role in {"venue", "equipment", "resident"} else max(4, max(values, default=0))
    chart_unit = "%" if role in {"venue", "equipment", "resident"} else " events"
    context["chart"] = [
        {
            "label": day.strftime("%a"),
            "value": value,
            "height": round(100 * value / chart_max) if chart_max else 0,
        }
        for day, value in zip(dates, values)
    ]
    context["chart_max"] = chart_max
    context["chart_middle"] = round(chart_max / 2)
    context["chart_unit"] = chart_unit
