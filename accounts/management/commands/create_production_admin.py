
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create the initial production admin account."

    def handle(self, *args, **options):
        email = os.getenv("BOOTSTRAP_ADMIN_EMAIL")
        password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD")

        if not email or not password:
            raise CommandError(
                "Production admin environment variables are missing."
            )

        User = get_user_model()
        email = User.objects.normalize_email(email).lower()

        if User.objects.filter(email=email).exists():
            raise CommandError(
                "An account with this email already exists. No changes made."
            )

        User.objects.create_superuser(
            email=email,
            password=password
        )

        self.stdout.write(
            self.style.SUCCESS("Production admin created successfully.")
        )
