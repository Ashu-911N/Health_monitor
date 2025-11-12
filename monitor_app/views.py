from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Patient, Alert, Vital

# ---------------- HOME PAGE ----------------
def home(request):
    return render(request, 'home.html')


# ---------------- LOGIN / LOGOUT ----------------
def role_login(request):
    # redirect logged-in users automatically
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('admin_dashboard')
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

            if role == 'admin' and user.is_superuser:
                return redirect('admin_dashboard')
            elif role == 'doctor' and user.is_staff:
                return redirect('dashboard')
            elif role == 'user':
                return redirect('user_dashboard')
            else:
                logout(request)
                messages.error(request, "Invalid role for this account.")
                return redirect('role_login')
        else:
            messages.error(request, "Invalid credentials.")
            return redirect('role_login')

    return render(request, 'auth/role_login.html')



def register_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        role = request.POST['role']

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('register_user')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect('register_user')

        # Create user account
        user = User.objects.create_user(username=username, password=password)

        # Assign role
        if role == 'doctor':
            user.is_staff = True
        elif role == 'admin':
            user.is_superuser = True
            user.is_staff = True
        else:
            user.is_staff = False
            user.is_superuser = False

        user.save()

        messages.success(request, "Account created successfully! Please login.")
        return redirect('role_login')

    return render(request, 'auth/register.html')


def logout_view(request):
    logout(request)
    return redirect('role_login')


# ---------------- DASHBOARDS ----------------
@login_required
def admin_dashboard(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'dashboard/admin_dashboard.html', {'users': users})

@login_required
def doctor_dashboard(request):
    patients = Patient.objects.all()
    alerts = Alert.objects.order_by('-created_at')[:5]
    return render(request, 'dashboard/doctor_dashboard.html', {'patients': patients, 'alerts': alerts})


@login_required
def user_dashboard(request):
    try:
        patient = Patient.objects.get(name=request.user.username)
    except Patient.DoesNotExist:
        return render(request, 'dashboard/user_dashboard.html', {'error': "No patient data found."})

    latest = patient.vital_set.last()
    history = patient.vital_set.all().order_by('-timestamp')[:10]
    alerts = Alert.objects.filter(patient=patient).order_by('-created_at')[:5]

    return render(request, 'dashboard/user_dashboard.html', {
        'patient': patient,
        'latest': latest,
        'history': history,
        'alerts': alerts
    })
