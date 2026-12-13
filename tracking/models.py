
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal


class EmployeeLocation(models.Model):

    attendance_session = models.ForeignKey(
        "attendance.AttendanceSession",
        on_delete=models.PROTECT,
        related_name="location_logs"
    )

    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        validators=[
            MinValueValidator(Decimal("-90")),
            MaxValueValidator(Decimal("90")),
        ]
    )

    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        validators=[
            MinValueValidator(Decimal("-180")),
            MaxValueValidator(Decimal("180")),
        ]
    )

    accuracy = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="GPS accuracy in meters"
    )

    address = models.TextField(
        blank=True
    )

    area = models.CharField(
        max_length=255,
        blank=True
    )

    locality = models.CharField(
        max_length=150,
        blank=True
    )

    city = models.CharField(
        max_length=100,
        blank=True
    )

    recorded_at = models.DateTimeField(
        default=timezone.now,
        db_index=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.attendance_session.employee.email} "
            f"- {self.recorded_at}"
        )

    class Meta:
        ordering = ["-recorded_at"]

        indexes = [
            models.Index(
                fields=["attendance_session", "recorded_at"],
                name="location_session_time_idx"
            ),
        ]
