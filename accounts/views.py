from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required

from .models import PatientProfile,DoctorProfile,CustomUser,Booking
from .forms import RegUserForm,PatientProfileForm,SpecializationForm,DoctorProfileForm,BookingForm,DepartmentForm

# Create your views here.

# login
def loginpage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request,user)
            return redirect(dashboard)
            # return HttpResponse(f"Welcome, {user.username}! You are logged in as a {user.role}.")
    return render(request,'login.html')

# logout
def logoutpage(request):
    logout(request)
    return redirect(loginpage)


# patient register 
def patient_register(request):
    if request.method == 'POST':
        form = RegUserForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.role = 'patient'
            patient.save()
            PatientProfile.objects.create(user=patient)
            return redirect(dashboard)
    else:
        form = RegUserForm()
    return render(request, 'patient_register.html', {'form':form})


# add department
def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(dashboard)
    else:
        form = DepartmentForm()
    return render(request, 'add_department.html', {'form':form})

# add specialization
def add_specialization(request):
    if request.method == 'POST':
        form = SpecializationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(dashboard)
    else:
        form = SpecializationForm()
    return render(request, 'add_specialization.html', {'form':form})


# doctor register
def doctor_register(request):
    if request.method == 'POST':
        form = RegUserForm(request.POST)
        if form.is_valid():
            doctor = form.save(commit=False)
            doctor.role = 'doctor'
            doctor.save()

            DoctorProfile.objects.create(user=doctor)
            return redirect(dashboard)
    else:
        form = RegUserForm()
    return render(request, 'doc_register.html', {'form':form})

# dashboard 
@login_required(login_url='loginpage')
def dashboard(request):
    if request.user.role == 'patient':
        return redirect(patient_dashboard)
    elif request.user.role == 'doctor':
        return redirect(doctor_dashboard)        
    elif request.user.role == 'admin':
         return redirect(admin_dashboard)
    # elif request.user.role == 'receptionist':
    #     return redirect(receptionist_dashboard)
    # elif request.user.role == 'medicalcoder':
    #     return redirect(medicalcoder_dashboard)
    else:
        return redirect(loginpage)


login_required(login_url='loginpage')
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect(loginpage)
    else:
        doctors = DoctorProfile.objects.all()
        patients = PatientProfile.objects.all()
        bookings = Booking.objects.all()
        return render(request, 'admin_dashboard.html', {'doctors': doctors, 'patients': patients, 'bookings': bookings})


# doctor dashboard
@login_required(login_url='loginpage')
def doctor_dashboard(request):
    if request.user.role != 'doctor':
        return redirect(loginpage)
    else:
        doctor_profile = DoctorProfile.objects.get(user=request.user)
        bookings = Booking.objects.filter(doctor=doctor_profile)
        return render(request, 'doctor_dashboard.html', {'doctor_profile': doctor_profile, 'bookings': bookings})

# patient dashboard
@login_required(login_url='loginpage')
def patient_dashboard(request):
    if request.user.role != 'patient':
        return redirect(loginpage)
    else:
        doctor_profile = DoctorProfile.objects.all()
        patient_profile = PatientProfile.objects.get(user=request.user)
        bookings = Booking.objects.filter(patient=patient_profile)
        return render(request, 'patient_dashboard.html', {'patient_profile': patient_profile, 'bookings': bookings,'doctor_profile': doctor_profile})


@login_required(login_url='loginpage')
def update_doctor_profile(request,pid):
    doctor_profile = DoctorProfile.objects.get(id=pid)
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST,request.FILES,instance=doctor_profile)
        if form.is_valid():
            data = form.save(commit=False)
            data.user = request.user
            data.save()
            return redirect(doctor_dashboard)
    else:
        form = DoctorProfileForm(instance=doctor_profile)
    return render(request, 'update_doctor_profile.html', {'form': form})

@login_required(login_url='loginpage')
def update_patient_profile(request,pid):
    patient_profile = PatientProfile.objects.get(id=pid)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST,request.FILES,instance=patient_profile)
        if form.is_valid():
            data = form.save(commit=False)
            data.user = request.user
            data.save()
            return redirect(patient_dashboard)
    else:
        form = PatientProfileForm(instance=patient_profile)
    return render(request, 'update_patient_profile.html', {'form': form})