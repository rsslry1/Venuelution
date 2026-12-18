from datetime import datetime, time, timedelta

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import AccountProfile
from accounts.permissions import role_required
from accounts.pagination import PAGE_SIZE_OPTIONS, paginate
from notifications.services import log_activity
from bookings.models import Booking, BookingEquipment, EQUIPMENT_IN_USE_STATUSES

from .forms import EquipmentCategoryForm, EquipmentForm, EquipmentInventoryForm
from .models import Equipment


@login_required
def availability(request):
    return render(
        request,
        "equipment/availability.html",
        {
            "equipment": Equipment.objects.filter(is_active=True).select_related(
                "category"
            )
        },
    )


@login_required
@role_required(AccountProfile.Role.ADMINISTRATOR)
def manage(request):
    category_form = EquipmentCategoryForm(prefix="category")
    equipment_form = EquipmentForm(prefix="equipment")
    if request.method == "POST":
        if request.POST.get("action") == "category":
            category_form = EquipmentCategoryForm(request.POST, prefix="category")
            if category_form.is_valid():
                category_form.save()
                messages.success(request, "Equipment category added.")
                return redirect("equipment:manage")
        elif request.POST.get("action") == "equipment":
            equipment_form = EquipmentForm(
                request.POST, request.FILES, prefix="equipment"
            )
            if equipment_form.is_valid():
                equipment_form.save()
                messages.success(request, "Equipment item added.")
                return redirect("equipment:manage")
    equipment, page_size = paginate(request, Equipment.objects.select_related("category"))
    return render(
        request,
        "equipment/manage.html",
        {
            "category_form": category_form,
            "equipment_form": equipment_form,
            "equipment": equipment,
            "page_obj": equipment,
            "page_size": page_size,
            "page_size_options": PAGE_SIZE_OPTIONS,
        },
    )


@login_required
@role_required(
    AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR
)
def inventory(request):
    equipment, page_size = paginate(request, Equipment.objects.select_related("category"))
    today = timezone.localdate()
    start = timezone.make_aware(datetime.combine(today, time.min))
    end = start + timedelta(days=1)
    scheduled_use = dict(
        BookingEquipment.objects.filter(
            returned_at__isnull=True,
            booking__start_at__lt=end,
            booking__end_at__gt=start,
            booking__status__in=EQUIPMENT_IN_USE_STATUSES,
        ).values("equipment_id").annotate(total=Sum("quantity")).values_list("equipment_id", "total")
    )
    for item in equipment:
        item.scheduled_in_use_quantity = scheduled_use.get(item.pk, 0)
        item.current_in_use_quantity = item.in_use_quantity + item.scheduled_in_use_quantity
    return render(
        request,
        "equipment/inventory.html",
        {"equipment": equipment, "page_obj": equipment, "page_size": page_size,
         "page_size_options": PAGE_SIZE_OPTIONS},
    )


@login_required
@role_required(AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR)
def allocations(request):
    allocations, page_size = paginate(
        request,
        BookingEquipment.objects.filter(returned_at__isnull=True)
        .select_related("booking", "equipment")
        .order_by("booking__end_at"),
    )
    for allocation in allocations:
        allocation.status_label = (
            "Awaiting return"
            if allocation.booking.end_at <= timezone.now()
            else "Allocated"
        )
    return render(request, "equipment/allocations.html", {
        "allocations": allocations, "page_obj": allocations, "page_size": page_size,
        "page_size_options": PAGE_SIZE_OPTIONS,
    })


@login_required
@role_required(AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR)
def return_allocation(request, pk):
    if request.method != "POST":
        return redirect("equipment:allocations")
    with transaction.atomic():
        allocation = get_object_or_404(
            BookingEquipment.objects.select_for_update().select_related("equipment", "booking"),
            pk=pk,
            returned_at__isnull=True,
        )
        item = Equipment.objects.select_for_update().get(pk=allocation.equipment_id)
        item.reserved_quantity = max(0, item.reserved_quantity - allocation.quantity)
        item.save(update_fields=["reserved_quantity"])
        allocation.returned_at = timezone.now()
        allocation.save(update_fields=["returned_at"])
    log_activity(
        request.user,
        "Equipment returned",
        f"Returned {allocation.quantity} {allocation.equipment.name} from {allocation.booking.event_name}.",
        booking=allocation.booking,
        equipment=allocation.equipment,
        scope="equipment",
    )
    messages.success(request, "Equipment return recorded and stock released.")
    return redirect("equipment:allocations")
@login_required
@role_required(
    AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR
)
def update_inventory(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    form = EquipmentInventoryForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        log_activity(
            request.user,
            "Equipment inventory updated",
            f"Updated inventory for {item.name}.",
            equipment=item,
            scope="inventory",
        )
        messages.success(request, f"{item.name} inventory was updated.")
        return redirect("equipment:inventory")
    return render(
        request,
        "equipment/inventory_form.html",
        {"form": form, "item": item},
    )

