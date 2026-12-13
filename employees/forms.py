
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Department, EmployeeProfile

User = get_user_model()


class EmployeeRegistrationForm(forms.Form):

    # Account information
    first_name = forms.CharField(
        max_length=150,
        label="First Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter first name",
        })
    )

    last_name = forms.CharField(
        max_length=150,
        label="Last Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter last name",
        })
    )

    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter email address",
        })
    )

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Enter password",
        })
    )

    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Confirm password",
        })
    )

    # Employee information
    employee_id = forms.CharField(
        max_length=20,
        label="Employee ID",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter employee ID",
        })
    )

    department = forms.ModelChoiceField(
        queryset=Department.objects.none(),
        label="Department",
        empty_label="Select Department",
        widget=forms.Select(attrs={
            "class": "form-select",
        })
    )

    phone_number = forms.CharField(
        max_length=15,
        label="Phone Number",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter phone number",
        })
    )

    designation = forms.CharField(
        max_length=100,
        label="Designation",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter designation",
        })
    )

    joining_date = forms.DateField(
        label="Joining Date",
        widget=forms.DateInput(attrs={
            "class": "form-control",
            "type": "date",
        })
    )

    address = forms.CharField(
        required=False,
        label="Address",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 3,
            "placeholder": "Enter address",
        })
    )

    profile_picture = forms.ImageField(
        required=False,
        label="Profile Picture"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["department"].queryset = (
            Department.objects.filter(is_active=True)
        )

    def clean_first_name(self):
        first_name = self.cleaned_data["first_name"].strip()

        if not first_name:
            raise ValidationError("First name cannot be empty.")

        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data["last_name"].strip()

        if not last_name:
            raise ValidationError("Last name cannot be empty.")

        return last_name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_password1(self):
        password = self.cleaned_data["password1"]

        user = User(
            email=self.cleaned_data.get("email", ""),
            first_name=self.cleaned_data.get("first_name", ""),
            last_name=self.cleaned_data.get("last_name", ""),
        )

        validate_password(password, user=user)

        return password

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data["password2"]

        if password1 and password1 != password2:
            raise ValidationError("Passwords do not match.")

        return password2

    def clean_employee_id(self):
        employee_id = self.cleaned_data["employee_id"].strip().upper()

        if EmployeeProfile.objects.filter(
            employee_id__iexact=employee_id
        ).exists():
            raise ValidationError(
                "This employee ID is already registered."
            )

        return employee_id


class EmployeeUpdateForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=150,
        label="First Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter first name",
        })
    )

    last_name = forms.CharField(
        max_length=150,
        label="Last Name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter last name",
        })
    )

    user_email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter email address",
        })
    )

    class Meta:
        model = EmployeeProfile

        fields = [
            "employee_id",
            "department",
            "phone_number",
            "designation",
            "joining_date",
            "address",
            "profile_picture",
        ]

        widgets = {
            "employee_id": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "department": forms.Select(attrs={
                "class": "form-select",
            }),
            "phone_number": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "designation": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "joining_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
            "address": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["department"].queryset = Department.objects.all()

        if self.instance and self.instance.pk:
            self.fields["first_name"].initial = (
                self.instance.user.first_name
            )
            self.fields["last_name"].initial = (
                self.instance.user.last_name
            )
            self.fields["user_email"].initial = (
                self.instance.user.email
            )

    def clean_first_name(self):
        first_name = self.cleaned_data["first_name"].strip()

        if not first_name:
            raise ValidationError("First name cannot be empty.")

        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data["last_name"].strip()

        if not last_name:
            raise ValidationError("Last name cannot be empty.")

        return last_name

    def clean_user_email(self):
        email = self.cleaned_data["user_email"].strip().lower()

        existing_users = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.user_id
        )

        if existing_users.exists():
            raise ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_employee_id(self):
        employee_id = self.cleaned_data["employee_id"].strip().upper()

        existing_profiles = EmployeeProfile.objects.filter(
            employee_id__iexact=employee_id
        ).exclude(
            pk=self.instance.pk
        )

        if existing_profiles.exists():
            raise ValidationError(
                "This employee ID is already registered."
            )

        return employee_id
