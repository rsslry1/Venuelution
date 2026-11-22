from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import AccountProfile
from accounts.permissions import role_required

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
    return render(
        request,
        "equipment/manage.html",
        {
            "category_form": category_form,
            "equipment_form": equipment_form,
            "equipment": Equipment.objects.select_related("category"),
        },
    )


@login_required
@role_required(
    AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR
)
def inventory(request):
    return render(
        request,
        "equipment/inventory.html",
        {"equipment": Equipment.objects.select_related("category")},
    )


@login_required
@role_required(
    AccountProfile.Role.EQUIPMENT_ADMIN, AccountProfile.Role.ADMINISTRATOR
)
def update_inventory(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    form = EquipmentInventoryForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{item.name} inventory was updated.")
        return redirect("equipment:inventory")
    return render(
        request,
        "equipment/inventory_form.html",
        {"form": form, "item": item},
    )
