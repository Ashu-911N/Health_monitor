from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Patient, Alert, Vital, PatientMessage
from django.urls import reverse


# ---------------- HOME PAGE ----------------
def home(request):
    return render(request, 'home.html')


# ---------------- LOGIN / LOGOUT ----------------
def role_login(request):

    # Redirect already logged-in users
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('/admin/')       # FIXED
        elif request.user.is_staff:
            return redirect('dashboard')
        else:
            return redirect('user_dashboard')

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        role = request.POST['role']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # --------- ROLE REDIRECTION ---------
            if role == 'admin' and user.is_superuser:
                return redirect('/admin/')      # FIXED
            elif role == 'doctor' and user.is_staff:
                return redirect('dashboard')
            elif role == 'user' and not user.is_staff and not user.is_superuser:
                return redirect('user_dashboard')

            logout(request)
            messages.error(request, "Invalid role for this account.")
            return redirect('role_login')

        messages.error(request, "Invalid credentials.")
        return redirect('role_login')

    return render(request, 'auth/role_login.html')



# ---------------- REGISTER ----------------
def register_user(request):
    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        role = request.POST['role']

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('register_user')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect('register_user')

        # Create user
        user = User.objects.create_user(username=username, password=password)

        if role == 'admin':
            user.is_superuser = True
            user.is_staff = True
        elif role == 'doctor':
            user.is_staff = True
        else:
            user.is_staff = False
            user.is_superuser = False

        user.save()

        messages.success(request, "Account created successfully! Please login.")
        return redirect('role_login')

    return render(request, 'auth/register.html')



# ---------------- LOGOUT ----------------
def logout_view(request):
    logout(request)
    return redirect('role_login')



# ---------------- DOCTOR DASHBOARD ----------------
@login_required
def doctor_dashboard(request):
    if not request.user.is_staff:
        return redirect('role_login')

    patients = Patient.objects.all()
    alerts = Alert.objects.order_by('-created_at')[:5]
    messages_list = PatientMessage.objects.order_by('-created_at')

    return render(request, 'dashboard/doctor_dashboard.html', {
        'patients': patients,
        'alerts': alerts,
        'messages': messages_list,
    })



# ---------------- USER DASHBOARD ----------------
@login_required
def user_dashboard(request):

    try:
        # LINKED PATIENT
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        return render(request, 'dashboard/user_dashboard.html', {
            'error': "No patient linked with this user. Contact admin."
        })

    # ----------- SEND MESSAGE -----------
    if request.method == 'POST':
        subject = request.POST.get('subject')
        text_msg = request.POST.get('text_message', '').strip()
        voice_msg = request.POST.get('voice_message', '').strip()

        final_message = f"{text_msg}\n{voice_msg}".strip()

        if final_message:
            PatientMessage.objects.create(
                patient=patient,
                subject=subject,
                message=final_message
            )
            messages.success(request, "Message sent to the doctor!")
            return redirect('user_dashboard')

    # ----------- FETCH VITALS -----------
    latest = patient.vital_set.last()
    history = patient.vital_set.all().order_by('-timestamp')[:10]
    alerts = Alert.objects.filter(patient=patient).order_by('-created_at')[:5]

    return render(request, 'dashboard/user_dashboard.html', {
        'patient': patient,
        'latest': latest,
        'history': history,
        'alerts': alerts
    })
