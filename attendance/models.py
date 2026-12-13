
from django.db import models
from django.conf import settings


class AttendanceSession(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="attendance_sessions"
    )

    login_time = models.DateTimeField()

    logout_time = models.DateTimeField(
        blank=True,
        null=True
    )

    total_working_seconds = models.PositiveBigIntegerField(
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.email} - {self.login_time}"

    @property
    def working_hours(self):
        return round(self.total_working_seconds / 3600, 2)
