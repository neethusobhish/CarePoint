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

class DoctorCreateForm(forms.Form):
        username = forms.CharField(max_length=150)
        email = forms.EmailField()
        password = forms.CharField(widget=forms.PasswordInput, min_length=8)
        first_name = forms.CharField(max_length=150, required=False)
        last_name = forms.CharField(max_length=150, required=False)
        department = forms.ModelChoiceField(queryset=Department.objects.all())
        specialization = forms.ModelChoiceField(queryset=Specialization.objects.all())
        license_number = forms.CharField(max_length=50)
        qualifications = forms.CharField(max_length=150, required=False)
        experience_years = forms.IntegerField(min_value=0, initial=0)
        room_number = forms.CharField(max_length=10, required=False)
        available_days = forms.CharField(max_length=100, required=False)
        available_time = forms.CharField(max_length=100, required=False)
        address = forms.CharField(widget=forms.Textarea, required=False)
        consultaion_fee = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0)
        profile_pic = forms.ImageField(required=False)
        is_available = forms.BooleanField(required=False, initial=True)

        def clean_username(self):
            username = self.cleaned_data['username']
            if CustomUser.objects.filter(username=username).exists():
                raise forms.ValidationError('This username is already in use.')
            return username

        def clean_email(self):
            email = self.cleaned_data['email']
            if CustomUser.objects.filter(email=email).exists():
                raise forms.ValidationError('This email is already in use.')
            return email