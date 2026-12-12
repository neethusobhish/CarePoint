from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from django.utils.crypto import get_random_string

from .models import ( 
    CustomUser, Department,PatientProfile,DoctorProfile,Booking,
    Specialization, Prescription,ReceptionistProfile,
)

DATE_WIDGET = forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
TIME_WIDGET = forms.TimeInput(attrs={'type': 'time'}, format='%H:%M')




def unique_username_validator(base):
    "return a username derived from 'base' that is not used yet."
    base = (base or 'user').split('@')[0].split('@')[0][:140] or 'user'
    candidate, n = base, 1
    while CustomUser.objects.filter(username=candidate).exists():
        n += 1
        candidate = f"{base}{n}"
    return candidate

class UniqueUserFieldsMixin:
    " username /email uniqueness checks shared by the 'created account' forms."

    def clean_username(self):
        username = self.cleaned_data['username']
        if CustomUser.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('This username is already in use.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already in use.')
        return email





class RegUserForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ['username','first_name','last_name','email']



class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        exclude = ['user']
        labels = {'des':'medical notes','dob':'date of birth','emirates_id':'Emirates ID'}
        widgets = {
            'dob':DATE_WIDGET,
            'address':forms.Textarea(attrs={'rows':3}),
            'des':forms.Textarea(attrs={'rows':3}),
            'emirates_id':forms.TextInput(attrs={'placeholder':'784-YYYY-XXXXXXX-X'}),
        }


class PatientIntakeForm(forms.ModelForm):
    "Reception desk form: creates a patient account + profile , or edits one"
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150,required=False)
    email = forms.EmailField()

    field_order=['first_name','last_name','email','phone','emirates_id','dob',
                 'gender','nationality','address','des']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.temp_password = None
        user = self.instance.user  if self.instance and self.instance.pk else None
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email
        self.fields['phone'].required = True

    def clean_email(self):
        email = self.cleaned_data['email']
        qs = CustomUser.objects.filter(email__iexact=email)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        data = self.cleaned_data
        if profile.pk:
            user = profile.user
            user.first_name, user.last_name, user.email = data['first_name'], data['last_name'], data['email']
            user.save(update_fields=['first_name', 'last_name', 'email'])
        else:
            self.temp_password = get_random_string(10)
            user = CustomUser.objects.create_user(
                username=unique_username_validator(data['email']), email=data['email'],
                password=self.temp_password, first_name=data['first_name'],
                last_name=data['last_name'], role='patient')
            profile.user = user
        profile.save()
        return profile
    
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name','code','description','head_of_department','_active']
        labels = {'name': 'Department name' , 'code':'Department code', 'description':'Description','head_of_department':'Head of department','_active':'Active department'}
        widgets = {'description': forms.Textarea(attrs={'rows':3})}


class SpecializationForm(forms.ModelForm):
    class Meta:
        model = Specialization
        fields = ['department','specialization','_active']
        labels = {'department':'Department','specialization':'Specialization name', '_active':'Active specialization'}


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        exclude = ['user']    # a doctor must never be able to re-assign the profile to another user
        widgets = {'address': forms.Textarea(attrs={'row':3})}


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


class ReceptionistCreateForm(UniqueUserFieldsMixin, forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    employee_id = forms.CharField(max_length=20, label='Employee ID')
    phone = forms.CharField(max_length=20, required=False)
    desk_number = forms.CharField(max_length=10, required=False, label='Desk / counter')
    shift = forms.ChoiceField(choices=ReceptionistProfile.SHIFT_CHOICES)
    department = forms.ModelChoiceField(queryset=Department.objects.all(), required=False)
    profile_pic = forms.ImageField(required=False)

    def clean_employee_id(self):
        value = self.cleaned_data['employee_id']
        if ReceptionistProfile.objects.filter(employee_id__iexact=value).exists():
            raise forms.ValidationError('This employee ID is already registered.')
        return value


class ReceptionistSelfForm(forms.ModelForm):
    """What a receptionist may change about their own profile."""
    class Meta:
        model = ReceptionistProfile
        fields = ['phone', 'desk_number', 'profile_pic']
        labels = {'desk_number': 'Desk / counter'}


# ---------------------------------------------------------------- bookings
class BookingForm(forms.ModelForm):
    """Patient-facing appointment request."""
    doctor = forms.ModelChoiceField(queryset=CustomUser.objects.none())
    date = forms.DateField(widget=DATE_WIDGET)

    class Meta:
        model = Booking
        fields = ['doctor', 'date', 'symptoms']
        widgets = {'symptoms': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe your symptoms'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = CustomUser.objects.filter(
            role='doctor', is_active=True, doctorprofile__is_available=True
        ).select_related('doctorprofile__specialization').order_by('first_name', 'username')
        self.fields['doctor'].label_from_instance = _doctor_label
        self.fields['date'].widget.attrs['min'] = timezone.localdate().isoformat()

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('Please choose today or a future date.')
        return date


def _doctor_label(user):
    profile = getattr(user, 'doctorprofile', None)
    spec = f' - {profile.specialization}' if profile else ''
    return f'Dr. {user.display_name}{spec}'


class ReceptionistBookingForm(forms.ModelForm):
    """Reception desk: book / reschedule an appointment for a patient."""
    patient = forms.ModelChoiceField(queryset=CustomUser.objects.none())
    doctor = forms.ModelChoiceField(queryset=CustomUser.objects.none())
    date = forms.DateField(widget=DATE_WIDGET)
    appointment_time = forms.TimeField(widget=TIME_WIDGET, label='Time')

    class Meta:
        model = Booking
        fields = ['patient', 'doctor', 'date', 'appointment_time', 'symptoms', 'notes']
        labels = {'notes': 'Desk notes (optional)'}
        widgets = {
            'symptoms': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = CustomUser.objects.filter(role='patient', is_active=True).order_by('first_name', 'username')
        self.fields['patient'].label_from_instance = lambda u: f'{u.display_name} ({u.email})'
        self.fields['doctor'].queryset = CustomUser.objects.filter(
            role='doctor', is_active=True, doctorprofile__is_available=True
        ).select_related('doctorprofile__specialization').order_by('first_name', 'username')
        self.fields['doctor'].label_from_instance = _doctor_label
        if self.instance and self.instance.pk:
            # patient cannot change when rescheduling; keep the current doctor selectable
            self.fields['patient'].disabled = True
            self.fields['doctor'].queryset = CustomUser.objects.filter(role='doctor').select_related('doctorprofile__specialization')

    def clean_date(self):
        date = self.cleaned_data['date']
        unchanged = bool(self.instance and self.instance.pk and self.instance.date == date)
        if date < timezone.localdate() and not unchanged:
            raise forms.ValidationError('Appointments cannot be booked in the past.')
        return date

    def clean(self):
        cleaned = super().clean()
        doctor, date, time = cleaned.get('doctor'), cleaned.get('date'), cleaned.get('appointment_time')
        if doctor and date and time:
            editing = bool(self.instance and self.instance.pk)
            moved = not editing or self.instance.date != date or self.instance.appointment_time != time
            clash = Booking.objects.filter(
                doctor=doctor, date=date, appointment_time=time,
                book_status__in=['pending', 'approved', 'checked_in'],
            )
            if self.instance and self.instance.pk:
                clash = clash.exclude(pk=self.instance.pk)
            if clash.exists():
                self.add_error('appointment_time', 'This doctor already has an appointment at that time.')
            if moved and date == timezone.localdate() and time < timezone.localtime().time().replace(second=0, microsecond=0):
                self.add_error('appointment_time', 'That time has already passed today.')
        return cleaned


# ---------------------------------------------------------------- prescriptions
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['diagnosis', 'medicines', 'instructions', 'follow_up_date']
        widgets = {
            'diagnosis': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter diagnosis'}),
            'medicines': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Medicine - strength - dose - frequency - duration'}),
            'instructions': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Patient instructions'}),
            'follow_up_date': DATE_WIDGET,
        }
