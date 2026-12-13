
from django.urls import path
from . import views

app_name = "tracking"

urlpatterns = [
    path(
        "record-location/",
        views.record_location,
        name="record_location"
    ),

    path(
        "employee/<str:employee_id>/history/",
        views.employee_location_history,
        name="employee_location_history"
    ),
]
