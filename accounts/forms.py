from django import forms
from .models import CustomUser, Department,PatientProfile,DoctorProfile,Booking, Specialization
from django.contrib.auth.forms import UserCreationForm



class RegUserForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = [
            'username',
            'email',
        ]


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        exclude = ['user']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = '__all__'

class SpecializationForm(forms.ModelForm):
    class Meta:
        model = Specialization
        fields = '__all__'

class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = '__all__'

class BookingForm(forms.ModelForm):
    date = forms.DateField(widget=forms.DateInput())
    class Meta:
        model = Booking
        exclude = ['patient','doctor','booking_status']