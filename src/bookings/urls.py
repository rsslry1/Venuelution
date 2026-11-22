from django.urls import path
from . import views

app_name = "bookings"
urlpatterns = [
    path("new/", views.create_booking, name="create"),
    path("mine/", views.my_bookings, name="my_bookings"),
    path("<int:pk>/cancel/", views.request_cancellation, name="cancel"),
    path("venue/", views.venue_queue, name="venue_queue"),
    path("venue/<int:pk>/<str:decision>/", views.venue_review, name="venue_review"),
    path("equipment/", views.equipment_queue, name="equipment_queue"),
    path(
        "equipment/<int:pk>/ready/", views.mark_equipment_ready, name="equipment_ready"
    ),
    path("cancellations/", views.cancellation_queue, name="cancellation_queue"),
    path(
        "cancellations/<int:pk>/<str:decision>/",
        views.review_cancellation,
        name="review_cancellation",
    ),
    path("reports/", views.reports, name="reports"),
    path("calendar/", views.calendar_view, name="calendar"),
]
