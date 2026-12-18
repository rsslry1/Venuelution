from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import AccountProfile
from accounts.pagination import PAGE_SIZE_OPTIONS, paginate

from .models import ActivityLog, Notification


@login_required
def inbox(request):
    notifications, page_size = paginate(
        request, request.user.notifications.select_related("booking")
    )
    return render(request, "notifications/inbox.html", {
        "notifications": notifications, "page_obj": notifications, "page_size": page_size,
        "page_size_options": PAGE_SIZE_OPTIONS,
    })


@login_required
def mark_read(request, pk):
    if request.method == "POST":
        notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
        notification.is_read = True
        notification.save(update_fields=["is_read"])
    return redirect("notifications:inbox")


@login_required
def mark_all_read(request):
    if request.method == "POST":
        request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect("notifications:inbox")


@login_required
def history(request):
    """Show only audit entries relevant to the signed-in workspace role."""
    role = (
        AccountProfile.Role.ADMINISTRATOR
        if request.user.is_superuser
        else request.user.account_profile.role
    )
    logs = ActivityLog.objects.select_related("actor", "booking", "equipment")
    if role == AccountProfile.Role.RESIDENT:
        logs = logs.filter(booking__resident=request.user)
        title = "My booking history"
        description = "A record of activity on your venue and equipment requests."
    elif role == AccountProfile.Role.VENUE_ADMIN:
        logs = logs.filter(
            booking__isnull=False,
            scope__in=[ActivityLog.Scope.BOOKING, ActivityLog.Scope.VENUE],
        )
        title = "Venue activity history"
        description = "Venue requests, approvals, rejections, and cancellations."
    elif role == AccountProfile.Role.EQUIPMENT_ADMIN:
        logs = logs.filter(
            Q(scope__in=[ActivityLog.Scope.EQUIPMENT, ActivityLog.Scope.INVENTORY]),
            Q(equipment__isnull=False) | Q(booking__equipment_requests__isnull=False),
        ).distinct()
        title = "Equipment activity history"
        description = "Equipment allocations, preparation, and inventory updates."
    else:
        title = "System activity history"
        description = "Administrative activity across bookings, venues, and equipment."
    logs, page_size = paginate(request, logs)
    return render(
        request,
        "notifications/history.html",
        {"logs": logs, "page_obj": logs, "page_size": page_size,
         "page_size_options": PAGE_SIZE_OPTIONS, "history_title": title,
         "history_description": description},
    )
