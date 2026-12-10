from django.urls import path
from .views import *

urlpatterns = [
    path('login/',loginpage,name='loginpage'),
    path('logout',logoutpage,name='logoutpage'),
    path('register',patient_register,name='patient_register'),
    path('doctor-register',doctor_register,name='doctor_register'),
    path('dashboard',dashboard,name='dashboard'),
    path('admin-dashboard',admin_dashboard,name='admin_dashboard'),
    path('admin-booking-status/<int:booking_id>/', admin_booking_status, name='admin_booking_status'),
    path('admin-doctor-add',admin_doctor_add,name='admin_doctor_add'),
    path('admin-doctor-availability/<int:doctor_id>/', admin_toggle_doctor, name='admin_toggle_doctor'),
    path('admin-department-add',admin_department_add,name='admin_department_add'),
    path('admin-specialization-add',admin_specialization_add,name='admin_specialization_add'),
    path('doctor-dashboard',doctor_dashboard,name='doctor_dashboard'),
    path('doctor-profile-edit',doctor_profile_edit,name='doctor_profile_edit'),
    path('doctor-booking-status/<int:booking_id>/', doctor_booking_status, name='doctor_booking_status'),
    path('patient-dashboard',patient_dashboard,name='patient_dashboard'),
]