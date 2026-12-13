
import json
from django.shortcuts import render, get_object_or_404, redirect
from decimal import Decimal, InvalidOperation
from datetime import datetime, time, timedelta
from django.db import transaction


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from attendance.models import AttendanceSession
from .models import EmployeeLocation
from .services.geocoding import get_location_details
from django.utils import timezone
from django.utils.dateparse import parse_date

from employees.models import EmployeeProfile


LOCATION_INTERVAL = timedelta(hours=1)



@login_required
@require_POST
def record_location(request):

    if request.user.role != "employee":
        return JsonResponse(
            {
                "success": False,
                "message": "Only employees can submit GPS locations."
            },
            status=403
        )

    # Validate the incoming JSON.
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON data."
            },
            status=400
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {
                "success": False,
                "message": "JSON data must be an object."
            },
            status=400
        )

    # Validate latitude and longitude.
    try:
        latitude = Decimal(str(data.get("latitude")))
        longitude = Decimal(str(data.get("longitude")))

        if not latitude.is_finite() or not longitude.is_finite():
            raise InvalidOperation

        if not Decimal("-90") <= latitude <= Decimal("90"):
            raise ValueError

        if not Decimal("-180") <= longitude <= Decimal("180"):
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        return JsonResponse(
            {
                "success": False,
                "message": "Invalid latitude or longitude."
            },
            status=400
        )

    # Validate GPS accuracy.
    accuracy = data.get("accuracy")

    if accuracy is not None:
        try:
            if isinstance(accuracy, bool):
                raise ValueError

            accuracy = float(accuracy)

            if not (0 <= accuracy < float("inf")):
                raise ValueError

        except (TypeError, ValueError):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Invalid GPS accuracy."
                },
                status=400
            )

    # Lock the active session so two simultaneous requests
    # cannot both pass the hourly check.
    with transaction.atomic():

        active_session = (
            AttendanceSession.objects
            .select_for_update()
            .filter(
                employee=request.user,
                status=AttendanceSession.Status.ACTIVE
            )
            .first()
        )

        if not active_session:
            return JsonResponse(
                {
                    "success": False,
                    "message": "No active attendance session found."
                },
                status=400
            )

        latest_location = (
            EmployeeLocation.objects
            .filter(attendance_session=active_session)
            .order_by("-recorded_at")
            .first()
        )

        current_time = timezone.now()

        # Enforce one saved location per hour.
        if latest_location:
            next_allowed_at = (
                latest_location.recorded_at + LOCATION_INTERVAL
            )

            if current_time < next_allowed_at:
                return JsonResponse(
                    {
                        "success": True,
                        "recorded": False,
                        "message": "A location has already been recorded within the last hour.",
                        "recorded_at": latest_location.recorded_at.isoformat(),
                        "next_allowed_at": next_allowed_at.isoformat()
                    },
                    status=200
                )

        # Save the GPS coordinates first.
        location = EmployeeLocation.objects.create(
            attendance_session=active_session,
            latitude=latitude,
            longitude=longitude,
            accuracy=accuracy,
            recorded_at=current_time
        )

    # Geoapify runs after the database transaction.
    # If geocoding is unavailable, the GPS coordinates remain saved.
    location_details = get_location_details(latitude, longitude)

    geocoding_status = "unavailable"

    if location_details:
        location.address = location_details.get("address", "")
        location.area = location_details.get("area", "")
        location.locality = location_details.get("locality", "")
        location.city = location_details.get("city", "")

        location.save(
            update_fields=[
                "address",
                "area",
                "locality",
                "city"
            ]
        )

        geocoding_status = "success"

    return JsonResponse(
        {
            "success": True,
            "recorded": True,
            "message": "Location recorded successfully.",
            "location_id": location.id,
            "recorded_at": location.recorded_at.isoformat(),
            "next_allowed_at": (
                location.recorded_at + LOCATION_INTERVAL
            ).isoformat(),
            "geocoding_status": geocoding_status,
            "address": location.address,
            "area": location.area,
            "locality": location.locality,
            "city": location.city
        },
        status=201
    )




@login_required
def employee_location_history(request, employee_id):

    if request.user.role != "admin":
        return redirect("dashboard:employee_dashboard")

    profile = get_object_or_404(
        EmployeeProfile.objects.select_related("user", "department"),
        employee_id=employee_id
    )

    selected_date = (
        parse_date(request.GET.get("date", ""))
        or timezone.localdate()
    )

    current_timezone = timezone.get_current_timezone()

    start_of_day = timezone.make_aware(
        datetime.combine(selected_date, time.min),
        current_timezone
    )

    start_of_next_day = timezone.make_aware(
        datetime.combine(
            selected_date + timedelta(days=1),
            time.min
        ),
        current_timezone
    )

    locations = EmployeeLocation.objects.filter(
        attendance_session__employee=profile.user,
        recorded_at__gte=start_of_day,
        recorded_at__lt=start_of_next_day
    ).select_related(
        "attendance_session",
        "attendance_session__employee"
    ).order_by("-recorded_at")

    # Prepare GPS records for the map in chronological order.
    map_locations = []

    for location in locations.order_by("recorded_at"):

        map_locations.append({
            "latitude": float(location.latitude),
            "longitude": float(location.longitude),
            "recorded_at": location.recorded_at.isoformat(),
            "accuracy": location.accuracy,
            "address": location.address or "",
            "area": location.area or "",
            "locality": location.locality or "",
            "city": location.city or "",
        })

    context = {
        "profile": profile,
        "locations": locations,
        "selected_date": selected_date,
        "total_locations": locations.count(),
        "map_locations": map_locations,
    }

    return render(
        request,
        "tracking/employee_location_history.html",
        context
    )

