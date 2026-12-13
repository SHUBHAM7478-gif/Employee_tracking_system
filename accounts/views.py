
from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.utils import timezone

from .forms import EmployeeLoginForm
from employees.models import EmployeeProfile
from attendance.models import AttendanceSession

User = get_user_model()


def employee_login(request):

    # Redirect already authenticated users according to their role.
    if request.user.is_authenticated:

        if request.user.role == User.Role.ADMIN:
            return redirect("dashboard:admin_dashboard")

        return redirect("dashboard:employee_dashboard")

    if request.method == "POST":

        form = EmployeeLoginForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()
            selected_role = form.cleaned_data["role"]

            # Verify selected role against the actual database role.
            if user.role != selected_role:

                form.add_error(
                    None,
                    "The selected role does not match your account."
                )

            elif user.role == User.Role.ADMIN:

                # Admin login does not create an attendance session.
                login(request, user)

                return redirect("dashboard:admin_dashboard")

            elif user.role == User.Role.EMPLOYEE:

                with transaction.atomic():

                    employee_user = User.objects.select_for_update().get(
                        pk=user.pk
                    )

                    profile_exists = EmployeeProfile.objects.filter(
                        user=employee_user,
                        is_active=True
                    ).exists()

                    if not profile_exists:

                        form.add_error(
                            None,
                            "Your employee profile is inactive or unavailable."
                        )

                    else:

                        active_session = AttendanceSession.objects.filter(
                            employee=employee_user,
                            status=AttendanceSession.Status.ACTIVE
                        ).exists()

                        if active_session:

                            form.add_error(
                                None,
                                "You already have an active attendance session."
                            )

                        else:

                            AttendanceSession.objects.create(
                                employee=employee_user,
                                login_time=timezone.now(),
                                status=AttendanceSession.Status.ACTIVE
                            )

                            login(request, employee_user)

                            return redirect(
                                "dashboard:employee_dashboard"
                            )

    else:

        form = EmployeeLoginForm(request)

    return render(
        request,
        "accounts/login.html",
        {"form": form}
    )


@login_required
def employee_logout(request):

    if request.method != "POST":

        if request.user.role == User.Role.ADMIN:
            return redirect("dashboard:admin_dashboard")

        return redirect("dashboard:employee_dashboard")

    # Only employees have attendance sessions to complete.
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
                    0, int(duration.total_seconds())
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

    logout(request)

    return redirect("accounts:login")
