from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User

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

# doctor specialization model
class Specialization(models.Model):
    specialization =models.CharField()


# doctor profile model
class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='doctors')
    address = models.TextField()
    specialization = models.OneToOneField(Specialization,on_delete=models.CASCADE)
    consultaion_fee = models.DecimalField()

    def __str__(self):
        return self.user.username


# patient profile models
class PatientProfile(models.Model):
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE)
    age = models.IntegerField(null=True)
    des = models.TextField(blank=True)
    phone = models.IntegerField(null=True)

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