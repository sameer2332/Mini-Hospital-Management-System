from django.db import models
from django.contrib.auth.models import User

ROLE_CHOICES = (
    ('doctor', 'Doctor'),
    ('patient', 'Patient'),
)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return self.user.username

class AvailabilitySlot(models.Model):
    doctor = models.ForeignKey(Profile, on_delete=models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

class Booking(models.Model):
    patient = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='patient_bookings')
    doctor = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='doctor_bookings')
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
