from django.contrib import admin
from .models import AttendanceSession

# Register your models here.

@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):

    list_display = (
        "employee",
        "login_time",
        "logout_time",
        "working_hours",
        "status",
    )

    list_filter = (
        "status",
        "login_time",
    )

    search_fields = (
        "employee__email",
    )

    readonly_fields = (
        "login_time",
        "logout_time",
        "total_working_seconds",
        "created_at",
        "updated_at",
    )

    ordering = ("-login_time",)