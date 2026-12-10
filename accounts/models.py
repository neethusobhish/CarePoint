import re

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

# Create your models here.

# custom user model
class CustomUser(AbstractUser):
    username = models.CharField(unique=True)
    email = models.EmailField(unique=True)

    ROLE_CHOICES = (
        ('admin','Admin'),
        ('doctor','Doctor'),
        ('patient','Patient'),
        ('receptionist','Receptionist'),
        ('meddical coder','Medical coder')
    )

    role = models.CharField(choices=ROLE_CHOICES, default='admin')


# validate emirates id
def validate_emirates_id(value):
    '''
    Validates the format of an UAE Emirates ID: 784-YYYY-XXXXXXXX-Z(15 digits total).
    Example: 784-2000-1234567-1'''
    pattern = r'^784-\d{4}-\d{7}-\d$'
    if not re.match(pattern, value):
        raise ValidationError("" \
        "Invalid Emirates ID format. Expected format: 784-YYYY-XXXXXXX-Z (e.g., 784-1992-1234567-1)"
        )

# department model
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    head_of_department = models.CharField(blank=True,null=True )
    _active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']


    def __str__(self):
        return self.name


# doctor specialization model
class Specialization(models.Model):
    department = models.ForeignKey(Department,on_delete=models.CASCADE,null=True)
    specialization = models.CharField(max_length=100, unique=True)
    _active = models.BooleanField(default=True)

    def __str__(self):
        return self.specialization


# doctor profile model
class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    department = models.ForeignKey(Department,on_delete=models.CASCADE,null=True)
    specialization = models.ForeignKey(Specialization,on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='doctors')
    license_number = models.CharField(max_length=50, unique=True,null=True)
    qualifications = models.CharField(max_length=150,null=True)
    experience_years = models.PositiveIntegerField(default=5)
    room_number = models.CharField(max_length=10,null=True)
    available_days = models.CharField(max_length=100,null=True)
    available_time = models.CharField(max_length=100,null=True)
    address = models.TextField()
    consultaion_fee = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.user.username} - {self.specialization.specialization}"


# insurance provider model
class InsuranceProvider(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    default_copay_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    max_copay_limit_aed = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    is_government_scheme = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

# patient profile models
class PatientProfile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    emirates_id = models.CharField(max_length=18, unique=True, validators=[validate_emirates_id],null=True)
    dob = models.DateField(null=True)
    des = models.TextField(blank=True)
    phone = models.IntegerField(null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, null=True)
    nationality = models.CharField(max_length=50, null=True)
    address = models.TextField(null=True)


    def __str__(self):
        return self.user.username

# consultaion booking model
class Booking(models.Model):
    status = (
        ('pending','pending'),
        ('approved','approved'),
        ('rejected','rejected')
    )

    patient = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='patient_data')
    doctor = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='doctor_data')
    symptoms = models.TextField()
    date = models.DateField()
    book_status = models.CharField(choices=status,default='pending')