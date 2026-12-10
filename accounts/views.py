from django.shortcuts import get_object_or_404, render,redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import HttpResponse
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test


from .models import Department, InsuranceProvider, PatientProfile,DoctorProfile,CustomUser,Booking, Specialization
from .forms import RegUserForm,PatientProfileForm,SpecializationForm,DoctorProfileForm,BookingForm,DepartmentForm,DoctorCreateForm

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



def admin_required(view):
    return user_passes_test(
        lambda u: u.is_authenticated and (
            u.is_superuser or u.role == 'admin'
        ),
        login_url='loginpage'
    )(view)



def doctor_required(view):
    return user_passes_test(
        lambda u: u.is_authenticated and u.role == 'doctor',
        login_url='loginpage'
    )(view)




@admin_required
def admin_dashboard(request):
    context = {
        'doctors': DoctorProfile.objects.select_related('user', 'department', 'specialization').all(),
        'patients': PatientProfile.objects.select_related('user').all(),
        'bookings': Booking.objects.select_related('patient', 'doctor').order_by('-date'),
        'departments': Department.objects.all(),
        'specializations': Specialization.objects.select_related('department').all(),
        'insurances': InsuranceProvider.objects.all(),
        'doctor_count': DoctorProfile.objects.count(), 'patient_count': PatientProfile.objects.count(),
        'booking_count': Booking.objects.count(), 'pending_count': Booking.objects.filter(book_status='pending').count(),
    }
        # return render(request, 'admin_dashboard.html', {'doctors': doctors, 'patients': patients, 'bookings': bookings})
        # return render(request, 'adm/home.html', {'doctors': doctors, 'patients': patients, 'bookings': bookings})
    return render(request, 'adm/home.html', context)



@admin_required
def admin_doctor_add(request):
    form = DoctorCreateForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        user = CustomUser.objects.create_user(username=d['username'], email=d['email'], password=d['password'],
            first_name=d['first_name'], last_name=d['last_name'], role='doctor')
        DoctorProfile.objects.create(user=user, department=d['department'], specialization=d['specialization'],
            license_number=d['license_number'], qualifications=d['qualifications'], experience_years=d['experience_years'],
            room_number=d['room_number'], available_days=d['available_days'], available_time=d['available_time'],
            address=d['address'], consultaion_fee=d['consultaion_fee'], profile_pic=d.get('profile_pic') or '', is_available=d['is_available'])
        messages.success(request, 'Doctor account and profile created.')
        return redirect('admin_dashboard')
    return render(request, 'form_page.html', {'form': form, 'page_title': 'Add doctor'})


@admin_required
@require_POST
def admin_booking_status(request,booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    status = request.POST.get('status')
    if status in {'pending', 'approved', 'rejected'}:
        booking.book_status = status
        booking.save(update_fields=['book_status'])
        messages.success(request, f'Appointment marked {status}.')
    return redirect('admin_dashboard')

@admin_required
@require_POST
def admin_toggle_doctor(request,doctor_id):
    profile = get_object_or_404(DoctorProfile, pk=doctor_id)
    profile.is_available = not profile.is_available
    profile.save(update_fields=['is_available'])
    messages.success(request, 'Doctor availability updated.')
    return redirect ('admin_dashboard')

@admin_required
def admin_department_add(request):
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department added successfully.')
        return redirect('admin_dashboard')
    return render(request, 'form_page.html', {'form': form, 'page_title': 'Add department'})

@admin_required
def admin_specialization_add(request):
    form = SpecializationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Specialization added successfully.')
        return redirect('admin_dashboard')
    return render(request, 'form_page.html', {'form': form, 'page_title': 'Add specialization'})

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