from django.contrib import admin
from .models import Patient, Vital, Alert

admin.site.register(Patient)
admin.site.register(Vital)
admin.site.register(Alert)
