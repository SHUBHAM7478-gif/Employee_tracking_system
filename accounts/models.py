from django.db import models
from django.contrib.auth.models import AbstractUser

from .managers import CustomUserManager
# Create your models here.


class User(AbstractUser):
    class Role(models.TextChoices):

        ADMIN = "admin", "Admin"

        EMPLOYEE = 'employee', 'Employee'
    username = None

    email = models.EmailField(
        unique=True,
        max_length=255
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.email} ({self.role})"

    @property
    def is_admin(self):
        return self.role==self.Role.ADMIN