from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

# Register your models here.
from .models import User
from .forms import (
    CustomUsercreationForm,
    CustomUserChangeForm
)

@admin.register(User)
class CustomUserAdmin(UserAdmin):

    add_form = CustomUsercreationForm
    form = CustomUserChangeForm

    model = User

    ordering = ("email",)

    list_display = (
        "email",
        "role",
        "is_active",
        "is_staff",
        "date_joined"
    )

    list_filter = (
        "role",
        "is_active",
        "is_staff",
    )

    search_fields = ("email",)
    fieldsets = (
        (None, {
            "fields":(
                "email", 
                "password",
            )
        }),

        ("Permisssons", {
            "fields": ( 
                "role",
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",)
        }),

        ("Important dates", {
            "fields": (
                "last_login",
                "date_joined",
            )
        }),

    )
    add_fieldsets = (

        (None, {
            "classes": ("wide",),

            "fields": (
                "email",
                "role",
                "password1",
                "password2",
                "is_active",
                "is_staff",
            ),
        }),

    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )

    readonly_fields = (
        "date_joined",
        "last_login",
    )