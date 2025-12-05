from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from .models import Profile, AvailabilitySlot, Booking

def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        role = request.POST['role']

        user = User.objects.create_user(username=username, email=email, password=password)
        profile = user.profile
        profile.role = role
        profile.save()
        return redirect('login')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            if user.profile.role == "doctor":
                return redirect('doctor_dashboard')
            else:
                return redirect('patient_dashboard')

    return render(request, 'login.html')


@login_required
def doctor_dashboard(request):
    slots = AvailabilitySlot.objects.filter(doctor=request.user.profile)
    return render(request, 'doctor_dashboard.html', {"slots": slots})


@login_required
def create_slot(request):
    if request.method == 'POST':
        date = request.POST['date']
        start = request.POST['start']
        end = request.POST['end']

        AvailabilitySlot.objects.create(
            doctor=request.user.profile,
            date=date,
            start_time=start,
            end_time=end
        )

        return redirect('doctor_dashboard')

    return render(request, 'create_slot.html')


@login_required
def patient_dashboard(request):
    doctors = Profile.objects.filter(role='doctor')
    data = []

    for doc in doctors:
        slots = AvailabilitySlot.objects.filter(doctor=doc, is_booked=False)
        data.append((doc, slots))

    return render(request, 'patient_dashboard.html', {'data': data})


@login_required
def book_slot(request, slot_id):
    with transaction.atomic():
        slot = AvailabilitySlot.objects.select_for_update().get(id=slot_id)
        if slot.is_booked:
            return redirect('patient_dashboard')

        slot.is_booked = True
        slot.save()

        Booking.objects.create(
            patient=request.user.profile,
            doctor=slot.doctor,
            slot=slot
        )

    return redirect('patient_dashboard')
