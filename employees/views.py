
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction, IntegrityError

from .forms import EmployeeRegistrationForm, EmployeeUpdateForm
from accounts.models import User
from .models import EmployeeProfile

from django.db.models import Q
from .models import EmployeeProfile, Department

from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from attendance.models import AttendanceSession


@login_required
def employee_register(request):

    # Only admins can register employees.
    if request.user.role != User.Role.ADMIN:
        return redirect("dashboard:employee_dashboard")

    if request.method == "POST":

        form = EmployeeRegistrationForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            try:
                with transaction.atomic():

                    # 1. Create employee user account.
                    user = User(
                        first_name=form.cleaned_data["first_name"],
                        last_name=form.cleaned_data["last_name"],
                        email=form.cleaned_data["email"],
                        role=User.Role.EMPLOYEE
                    )

                    user.set_password(
                        form.cleaned_data["password1"]
                    )

                    user.save()

                    # 2. Create employee profile.
                    EmployeeProfile.objects.create(
                        user=user,
                        employee_id=form.cleaned_data["employee_id"],
                        department=form.cleaned_data["department"],
                        phone_number=form.cleaned_data["phone_number"],
                        designation=form.cleaned_data["designation"],
                        joining_date=form.cleaned_data["joining_date"],
                        address=form.cleaned_data["address"],
                        profile_picture=form.cleaned_data.get(
                            "profile_picture"
                        )
                    )

                messages.success(
                    request,
                    "Employee registered successfully."
                )

                return redirect("employees:register")

            except IntegrityError:
                form.add_error(
                    None,
                    "Registration failed. Email or Employee ID may already exist."
                )

    else:
        form = EmployeeRegistrationForm()

    return render(
        request,
        "employees/register.html",
        {"form": form}
    )

@login_required
def employee_list(request):

    # Only admins can view employee records.
    if request.user.role != User.Role.ADMIN:
        return redirect("dashboard:employee_dashboard")

    employees = EmployeeProfile.objects.select_related(
        "user",
        "department"
    ).order_by("employee_id")

    # Search employees.
    search_query = request.GET.get("q", "").strip()

    if search_query:
        employees = employees.filter(
            Q(employee_id__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(designation__icontains=search_query) |
            Q(department__name__icontains=search_query)
        )

    # Filter by department.
    selected_department = request.GET.get("department", "")

    if selected_department.isdigit():
        employees = employees.filter(
            department_id=int(selected_department)
        )
    else:
        selected_department = ""

    departments = Department.objects.all().order_by("name")

    context = {
        "employees": employees,
        "departments": departments,
        "search_query": search_query,
        "selected_department": selected_department,
    }

    return render(
        request,
        "employees/employee_list.html",
        context
    )



@login_required
def employee_edit(request, employee_id):

    if request.user.role != User.Role.ADMIN:
        return redirect("dashboard:employee_dashboard")

    employee = get_object_or_404(
        EmployeeProfile.objects.select_related("user"),
        pk=employee_id
    )

    if request.method == "POST":

        form = EmployeeUpdateForm(
            request.POST,
            request.FILES,
            instance=employee
        )

        if form.is_valid():

            try:
                with transaction.atomic():

                    profile = form.save(commit=False)

                    user = User.objects.select_for_update().get(
                        pk=employee.user_id
                    )


                    user.first_name = form.cleaned_data["first_name"]
                    user.last_name = form.cleaned_data["last_name"]
                    user.email = form.cleaned_data["user_email"]
                    user.save(update_fields=[
                        "first_name",
                        "last_name",
                        "email"])

                    profile.user = user
                    profile.save()

                messages.success(
                    request,
                    "Employee details updated successfully."
                )

                return redirect("employees:list")

            except IntegrityError:
                form.add_error(
                    None,
                    "Update failed. Email or Employee ID may already exist."
                )

    else:
        form = EmployeeUpdateForm(instance=employee)

    return render(
        request,
        "employees/employee_edit.html",
        {
            "form": form,
            "employee": employee,
        }
    )


@login_required
@require_POST
def employee_toggle_status(request, employee_id):

    if request.user.role != User.Role.ADMIN:
        return redirect("dashboard:employee_dashboard")

    with transaction.atomic():

        employee = get_object_or_404(
            EmployeeProfile.objects.select_for_update(),
            pk=employee_id
        )

        user = User.objects.select_for_update().get(
            pk=employee.user_id
        )

        # Do not deactivate an employee with an active attendance session.
        if employee.is_active and AttendanceSession.objects.filter(
            employee=user,
            status=AttendanceSession.Status.ACTIVE
        ).exists():

            messages.error(
                request,
                "This employee has an active attendance session. "
                "They must complete attendance before deactivation."
            )

            return redirect("employees:list")

        new_status = not employee.is_active

        employee.is_active = new_status
        user.is_active = new_status

        employee.save(update_fields=["is_active", "updated_at"])
        user.save(update_fields=["is_active"])

    if new_status:
        messages.success(request, "Employee activated successfully.")
    else:
        messages.success(request, "Employee deactivated successfully.")

    return redirect("employees:list")


