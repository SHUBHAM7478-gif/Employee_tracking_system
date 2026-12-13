
from datetime import datetime, time, timedelta
from collections import defaultdict

from django.views.decorators.http import require_POST
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model, logout
from django.utils import timezone
from django.utils.dateparse import parse_date

from employees.models import EmployeeProfile, Department
from attendance.models import AttendanceSession

User = get_user_model()


@login_required
def admin_dashboard(request):

    if request.user.role != User.Role.ADMIN:
        return redirect("dashboard:employee_dashboard")

    today = timezone.localdate()
    now = timezone.now()

    # --------------------------------------------------
    # 1. Read and validate filters
    # --------------------------------------------------

    selected_date = parse_date(request.GET.get("date", "")) or today

    selected_employee = request.GET.get("employee", "").strip()
    selected_department = request.GET.get("department", "").strip()

    # Employee options for the dropdown.
    employee_options = EmployeeProfile.objects.filter(
        user__role=User.Role.EMPLOYEE
    ).select_related(
        "user"
    ).order_by(
        "user__first_name",
        "user__last_name"
    )

    # Department options for the dropdown.
    department_options = Department.objects.all().order_by("name")

    # Base employee profile queryset.
    profiles = EmployeeProfile.objects.filter(
        user__role=User.Role.EMPLOYEE
    ).select_related(
        "user",
        "department"
    ).order_by("employee_id")

    # Validate employee filter.
    if selected_employee:
        if profiles.filter(user_id=selected_employee).exists():
            profiles = profiles.filter(user_id=selected_employee)
        else:
            selected_employee = ""

    # Validate department filter.
    if selected_department:
        if department_options.filter(pk=selected_department).exists():
            profiles = profiles.filter(
                department_id=selected_department
            )
        else:
            selected_department = ""

    # --------------------------------------------------
    # 2. Calculate selected date range
    # --------------------------------------------------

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

    # --------------------------------------------------
    # 3. Retrieve attendance sessions for selected date
    # --------------------------------------------------

    sessions = AttendanceSession.objects.filter(
        login_time__gte=start_of_day,
        login_time__lt=start_of_next_day
    ).select_related(
        "employee"
    ).order_by("-login_time")

    # Group sessions by employee.
    sessions_by_employee = defaultdict(list)

    for session in sessions:
        sessions_by_employee[session.employee_id].append(session)

    # --------------------------------------------------
    # 4. Build employee attendance rows
    # --------------------------------------------------

    employee_rows = []

    total_working_seconds = 0
    active_employees = 0
    completed_employees = 0

    for profile in profiles:

        employee_sessions = sessions_by_employee.get(
            profile.user_id,
            []
        )

        employee_seconds = 0
        active_session = None

        for session in employee_sessions:

            if session.status == AttendanceSession.Status.ACTIVE:

                if active_session is None:
                    active_session = session

                elapsed = max(
                    0,
                    int((now - session.login_time).total_seconds())
                )

                employee_seconds += elapsed

            else:
                employee_seconds += session.total_working_seconds

        # Determine attendance status.
        if active_session:
            status = "Active"
            active_employees += 1

        elif employee_sessions:
            status = "Completed"
            completed_employees += 1

        else:
            status = "Not logged in"

        # Sessions are ordered newest first.
        latest_session = (
            employee_sessions[0]
            if employee_sessions
            else None
        )

        total_working_seconds += employee_seconds

        employee_rows.append({
            "profile": profile,
            "status": status,
            "latest_session": latest_session,
            "working_hours": round(
                employee_seconds / 3600, 2
            ),
        })

    # --------------------------------------------------
    # 5. Summary statistics
    # --------------------------------------------------

    total_employees = len(employee_rows)

    context = {
        "employee_rows": employee_rows,

        "total_employees": total_employees,
        "active_employees": active_employees,
        "completed_employees": completed_employees,

        "not_logged_in": (
            total_employees
            - active_employees
            - completed_employees
        ),

        "total_working_hours": round(
            total_working_seconds / 3600, 2
        ),

        # Filter dropdown data.
        "employee_options": employee_options,
        "department_options": department_options,

        # Current filter values.
        "selected_date": selected_date,
        "selected_employee": selected_employee,
        "selected_department": selected_department,

        # Keep this variable for the existing template.
        "today": selected_date,
    }

    return render(
        request,
        "dashboard/admin_dashboard.html",
        context
    )


@login_required
def employee_dashboard(request):

    if request.user.role != User.Role.EMPLOYEE:
        return redirect("dashboard:admin_dashboard")

    profile = EmployeeProfile.objects.filter(
        user=request.user,
        is_active=True
    ).select_related("department").first()

    active_session = AttendanceSession.objects.filter(
        employee=request.user,
        status=AttendanceSession.Status.ACTIVE
    ).first()

    login_timestamp = None

    if active_session:
        login_timestamp = timezone.localtime(
            active_session.login_time
        ).isoformat()

    context = {
        "profile": profile,
        "active_session": active_session,
        "login_timestamp": login_timestamp,
    }

    return render(
        request,
        "dashboard/employee_dashboard.html",
        context
    )


@login_required
@require_POST
def logout_view(request):

    # Complete attendance only when an employee logs out.
    if request.user.role == User.Role.EMPLOYEE:

        with transaction.atomic():

            employee_user = User.objects.select_for_update().get(
                pk=request.user.pk
            )

            active_session = (
                AttendanceSession.objects.select_for_update()
                .filter(
                    employee=employee_user,
                    status=AttendanceSession.Status.ACTIVE
                )
                .first()
            )

            if active_session:

                logout_time = timezone.now()

                active_session.logout_time = logout_time

                duration = logout_time - active_session.login_time

                active_session.total_working_seconds = max(
                    0,
                    int(duration.total_seconds())
                )

                active_session.status = AttendanceSession.Status.COMPLETED

                active_session.save(
                    update_fields=[
                        "logout_time",
                        "total_working_seconds",
                        "status",
                        "updated_at"
                    ]
                )

    # Both admin and employee sessions are logged out here.
    logout(request)

    return redirect("accounts:login")
