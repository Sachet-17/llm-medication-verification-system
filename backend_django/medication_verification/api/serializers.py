"""
Django REST Framework serializers
"""
from rest_framework import serializers
from medication_verification.models import Patient, Medication, Verification, Reconciliation


class MedicationSerializer(serializers.ModelSerializer):
    """Serializer for Medication model"""
    class Meta:
        model = Medication
        fields = [
            'id', 'name', 'generic_name', 'dosage', 'frequency',
            'route', 'duration', 'instructions', 'status',
            'confidence_score', 'extracted_from', 'metadata',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for Patient model"""
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'first_name', 'last_name',
            'date_of_birth', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class VerificationSerializer(serializers.ModelSerializer):
    """Serializer for Verification model"""
    medications = MedicationSerializer(many=True, read_only=True)
    patient = PatientSerializer(read_only=True)
    
    class Meta:
        model = Verification
        fields = [
            'id', 'request_id', 'patient', 'input_type',
            'extracted_text', 'processing_time', 'accuracy_score',
            'medications', 'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class VerificationCreateSerializer(serializers.Serializer):
    """Serializer for creating verification from FastAPI"""
    request_id = serializers.CharField()
    patient_id = serializers.CharField(required=False, allow_null=True)
    medications = MedicationSerializer(many=True)
    extracted_text = serializers.CharField(required=False, allow_blank=True)
    processing_time = serializers.FloatField(required=False)
    input_type = serializers.CharField(required=False, default='typed')
    metadata = serializers.JSONField(required=False, default=dict)


class ReconciliationSerializer(serializers.ModelSerializer):
    """Serializer for Reconciliation model"""
    current_medications = MedicationSerializer(many=True, read_only=True)
    new_medications = MedicationSerializer(many=True, read_only=True)
    added_medications = MedicationSerializer(many=True, read_only=True)
    removed_medications = MedicationSerializer(many=True, read_only=True)
    patient = PatientSerializer(read_only=True)
    
    class Meta:
        model = Reconciliation
        fields = [
            'id', 'patient', 'current_medications', 'new_medications',
            'added_medications', 'removed_medications', 'conflicts',
            'processing_time', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

