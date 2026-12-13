
from django.contrib.auth.forms import (
    UserChangeForm,
    UserCreationForm,
    AuthenticationForm,
)
from django import forms

from .models import User


class CustomUsercreationForm(UserCreationForm):

    class Meta:
        model = User
        fields = ("email", "role")


class CustomUserChangeForm(UserChangeForm):

    class Meta:
        model = User
        fields = "__all__"


class EmployeeLoginForm(AuthenticationForm):

    username = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your email address",
            "autofocus": True,
        })
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your password",
        })
    )

    role = forms.ChoiceField(
        label="Login as",
        choices=User.Role.choices,
        widget=forms.Select(attrs={
            "class": "form-select",
        })
    )
