from django.urls import path
from . import views

app_name = "venues"
urlpatterns = [
    path("availability/", views.availability, name="availability"),
    path("manage/", views.manage, name="manage"),
]
