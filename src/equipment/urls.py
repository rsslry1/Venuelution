from django.urls import path
from . import views

app_name = "equipment"
urlpatterns = [
    path("availability/", views.availability, name="availability"),
    path("manage/", views.manage, name="manage"),
    path("inventory/", views.inventory, name="inventory"),
    path("inventory/<int:pk>/", views.update_inventory, name="update_inventory"),
]
