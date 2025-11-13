from django.db import models
from django.contrib.auth.models import User

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    device_id = models.CharField(max_length=50, unique=True)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    assigned_doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doctor_patients', limit_choices_to={'is_staff': True})
    village = models.CharField(max_length=100)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Vital(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    heart_rate = models.IntegerField()
    spo2 = models.IntegerField()
    temperature = models.FloatField()
    air_quality = models.FloatField(null=True, blank=True)   # <-- NEW FIELD
    timestamp = models.DateTimeField(auto_now_add=True)


class Alert(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=100)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)

class PatientMessage(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)
