
import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create the initial production admin account."

    def handle(self, *args, **options):
        email = os.getenv("BOOTSTRAP_ADMIN_EMAIL")
        password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD")

        # Skip safely when bootstrap credentials are not configured.
        if not email and not password:
            self.stdout.write("Admin bootstrap skipped.")
            return

        if not email or not password:
            raise CommandError(
                "Both admin bootstrap environment variables are required."
            )

        User = get_user_model()
        email = User.objects.normalize_email(email).lower()

        # Never overwrite an existing account.
        if User.objects.filter(email=email).exists():
            self.stdout.write("Admin account already exists. No changes made.")
            return

        User.objects.create_superuser(
            email=email,
            password=password
        )

        self.stdout.write(
            self.style.SUCCESS("Production admin created successfully.")
        )
