from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from monitor_app.models import Patient, Vital, Alert
import json
from django.utils.timezone import localtime


# --------------------------------------------------
# LIVE DATA API (User Dashboard Auto-Refresh)
# --------------------------------------------------
def get_live_data(request, patient_id):
    try:
        patient = Patient.objects.get(id=patient_id)

    except Patient.DoesNotExist:
        return JsonResponse({"error": "Patient not found"}, status=404)

    latest = patient.vital_set.last()

    # Format latest vital
    latest_data = {
        "heart_rate": latest.heart_rate if latest else None,
        "spo2": latest.spo2 if latest else None,
        "temperature": latest.temperature if latest else None,
        "timestamp": localtime(latest.timestamp).strftime("%H:%M:%S %d-%m-%Y") if latest else ""
    }

    # Recent 10 vitals
    history = list(patient.vital_set.all()
                   .order_by('-timestamp')[:10]
                   .values("heart_rate", "spo2", "temperature", "timestamp"))

    # Format history timestamp
    for item in history:
        item["timestamp"] = localtime(item["timestamp"]).strftime("%H:%M:%S %d-%m-%Y")

    # Alerts
    alerts = list(Alert.objects.filter(patient=patient)
                  .order_by('-created_at')[:5]
                  .values("alert_type", "message", "created_at"))

    for a in alerts:
        a["created_at"] = localtime(a["created_at"]).strftime("%H:%M:%S %d-%m-%Y")

    return JsonResponse({
        "latest": latest_data,
        "history": history,
        "alerts": alerts
    })
    

# --------------------------------------------------
# SENSOR DATA RECEIVING API  (Arduino → Django)
# --------------------------------------------------

@csrf_exempt
def receive_sensor_data(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Only POST allowed"}, status=405)

    # Parse JSON
    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception as e:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    # Extract fields
    device_id = data.get("device_id")
    heart_rate = data.get("heart_rate")
    spo2 = data.get("spo2", 98)   # fallback
    temperature = data.get("temperature")
    air_quality = data.get("air_quality")  # NEW

    # Check Device ID
    if not device_id:
        return JsonResponse({"status": "error", "message": "Missing device_id"}, status=400)

    # Find the patient
    try:
        patient = Patient.objects.get(device_id=device_id)
    except Patient.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Device ID not found"}, status=404)

    # Save vitals (NOW INCLUDES AIR QUALITY)
    Vital.objects.create(
        patient=patient,
        heart_rate=heart_rate if heart_rate else 0,
        spo2=spo2,
        temperature=temperature if temperature else 0,
        air_quality=air_quality if air_quality else 0  # <-- NEW FIELD SAVED
    )

    # Generate Alerts
    if heart_rate and int(heart_rate) > 120:
        Alert.objects.create(
            patient=patient,
            alert_type="High Heart Rate",
            message=f"Heart rate is {heart_rate} BPM"
        )

    if temperature and float(temperature) > 38.0:
        Alert.objects.create(
            patient=patient,
            alert_type="High Temperature",
            message=f"Temperature is {temperature} °C"
        )

    if air_quality and float(air_quality) > 0.60:
        Alert.objects.create(
            patient=patient,
            alert_type="Poor Air Quality",
            message=f"Air Quality is {air_quality} (bad AQI)"
        )

    return JsonResponse({"status": "success", "message": "Data saved successfully"})
