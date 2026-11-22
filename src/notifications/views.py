from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Notification


@login_required
def inbox(request):
    notifications = request.user.notifications.select_related("booking")
    return render(request, "notifications/inbox.html", {"notifications": notifications})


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
