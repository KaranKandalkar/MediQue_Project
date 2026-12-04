from rest_framework import serializers
from .models import DoctorProfile, Department


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'description', 'icon', 'is_active']


class DoctorProfileSerializer(serializers.ModelSerializer):
    department = DepartmentSerializer(read_only=True)
    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = DoctorProfile
        fields = ['id', 'full_name', 'department', 'specialization', 'qualification', 'room_number', 'avg_consultation_time', 'is_available']
