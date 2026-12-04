from rest_framework import serializers
from .models import QueueToken, Consultation
from patients.serializers import PatientProfileSerializer
from doctors.serializers import DoctorProfileSerializer


class QueueTokenSerializer(serializers.ModelSerializer):
    patient = PatientProfileSerializer(read_only=True)
    doctor = DoctorProfileSerializer(read_only=True)
    department = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = QueueToken
        fields = ['id', 'token_number', 'token_date', 'patient', 'doctor', 'department', 'priority', 'status', 'called_at', 'completed_at']


class ConsultationSerializer(serializers.ModelSerializer):
    patient = PatientProfileSerializer(read_only=True)
    doctor = DoctorProfileSerializer(read_only=True)
    token = QueueTokenSerializer(read_only=True)

    class Meta:
        model = Consultation
        fields = ['id', 'patient', 'doctor', 'token', 'start_time', 'end_time', 'notes']