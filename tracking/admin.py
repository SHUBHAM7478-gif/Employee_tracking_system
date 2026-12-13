
from django.contrib import admin
from .models import EmployeeLocation


@admin.register(EmployeeLocation)
class EmployeeLocationAdmin(admin.ModelAdmin):

    list_display = (
        "employee_email",
        "attendance_session",
        "latitude",
        "longitude",
        "accuracy",
        "area",
        "locality",
        "city",
        "recorded_at",
    )

    list_filter = (
        "city",
        "area",
        "locality",
        "recorded_at",
    )

    search_fields = (
        "attendance_session__employee__email",
        "area",
        "locality",
        "city",
        "address",
    )

    readonly_fields = (
        "employee_email",
        "attendance_session",
        "latitude",
        "longitude",
        "accuracy",
        "address",
        "area",
        "locality",
        "city",
        "recorded_at",
        "created_at",
    )

    ordering = ("-recorded_at",)

    @admin.display(
        description="Employee",
        ordering="attendance_session__employee__email",
    )
    def employee_email(self, obj):
        return obj.attendance_session.employee.email

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
