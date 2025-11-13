from django.contrib import admin
from .models import Patient, Vital, Alert, PatientMessage

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "device_id", "age", "gender", "assigned_doctor", "village")

@admin.register(Vital)
class VitalAdmin(admin.ModelAdmin):
    list_display = ("patient", "heart_rate", "spo2", "temperature", "air_quality", "timestamp")
    list_filter = ("patient", "timestamp")

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("patient", "alert_type", "message", "created_at", "acknowledged")
    list_filter = ("patient", "alert_type")

@admin.register(PatientMessage)
class PatientMessageAdmin(admin.ModelAdmin):
    list_display = ("patient", "subject", "created_at", "is_seen")
    list_filter = ("patient", "is_seen")
