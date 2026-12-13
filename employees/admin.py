from django.contrib import admin
from .models import Department, EmployeeProfile

# Register your models here.
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_active",)

    search_fields = ("name",)

    readonly_fields = ("created_at", "updated_at")


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "user",
        "department",
        "designation",
        "phone_number",
        "joining_date",
        "is_active",
    )

    list_filter = (
        "department",
        "is_active",
        "joining_date",
    )

    search_fields = (
        "employee_id",
        "user__email",
        "user__first_name",
        "user__last_name",
        "phone_number",
    )

    readonly_fields = ("created_at", "updated_at")

    autocomplete_fields = ("user", "department")

    ordering = ("employee_id",)