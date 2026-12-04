from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import PatientProfile


class PatientProfileSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = PatientProfile
        fields = ['id', 'user', 'display_name', 'patient_id', 'date_of_birth', 'gender', 'blood_group', 'emergency_contact', 'address']

    @extend_schema_field(serializers.CharField())
    def get_display_name(self, obj):
        return obj.user.display_name
