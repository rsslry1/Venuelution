from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.models import AccountProfile
from accounts.permissions import role_required
from bookings.models import Booking

from .forms import VenueForm
from .models import Venue


def availability(request):
    venues = Venue.objects.filter(is_active=True)
    start_at = request.GET.get("start_at")
    end_at = request.GET.get("end_at")
    if start_at and end_at:
        blocked = Booking.objects.filter(
            status__in=[
                Booking.Status.PENDING,
                Booking.Status.VENUE_APPROVED,
                Booking.Status.EQUIPMENT_REVIEW,
                Booking.Status.EQUIPMENT_READY,
                Booking.Status.CONFIRMED,
                Booking.Status.CANCELLATION_REQUESTED,
            ],
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).values_list("venue_id", flat=True)
        venues = venues.exclude(pk__in=blocked)
    return render(
        request,
        "venues/availability.html",
        {"venues": venues, "start_at": start_at, "end_at": end_at},
    )


@login_required
@role_required(AccountProfile.Role.ADMINISTRATOR)
def manage(request):
    form = VenueForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Venue added.")
        return redirect("venues:manage")
    return render(
        request,
        "venues/manage.html",
        {"form": form, "venues": Venue.objects.all()},
    )
