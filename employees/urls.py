from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('register/', views.employee_register, name="register"),
    path('list/', views.employee_list, name='list'),
    path(
        'edit/<int:employee_id>/',
        views.employee_edit,
        name='edit'
    ),

    path(
        'toggle-status/<int:employee_id>/',
        views.employee_toggle_status,
        name='toggle_status'
    ),
]
