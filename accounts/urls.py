from django.urls import path
from .views import *

urlpatterns = [
    path('login',loginpage,name='loginpage'),
    path('logout',logoutpage,name='logout'),
    path('register',patient_register,name='patient_register'),
    path('add-specialization',add_specialization,name='add_specialization'),
    path('doctor-register',doctor_register,name='doctor_register'),
    path('dashboard',dashboard,name='dashboard'),
    path('admin-dashboard',admin_dashboard,name='admin_dashboard'),
    path('doctor-dashboard',doctor_dashboard,name='doctor_dashboard'),
    path('patient-dashboard',patient_dashboard,name='patient_dashboard'),
]