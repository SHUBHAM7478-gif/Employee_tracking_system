from django.db import models
from django.conf import settings
# Create your models here.

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="employee_profile"
    )
    employee_id = models.CharField(
        max_length=20,
        unique=True
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="employees"
    )
    profile_picture = models.ImageField(
    upload_to="employee_profiles/",
    blank=True,
    null=True
    )

    phone_number = models.CharField(max_length=15)
    designation = models.CharField(max_length=100)

    joining_date = models.DateField()
    address = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee_id} - {self.user.email}"