"""
Django REST Framework views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from medication_verification.models import Patient, Medication, Verification, Reconciliation
from medication_verification.api.serializers import (
    PatientSerializer, MedicationSerializer, VerificationSerializer,
    VerificationCreateSerializer, ReconciliationSerializer
)
from medication_verification.services.reconciliation_service import ReconciliationService
from medication_verification.services.fastapi_client import FastAPIClient
import logging

logger = logging.getLogger(__name__)


class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for Patient model"""
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [AllowAny]  # For demo; use proper auth in production
    lookup_field = 'patient_id'


class MedicationViewSet(viewsets.ModelViewSet):
    """ViewSet for Medication model"""
    queryset = Medication.objects.all()
    serializer_class = MedicationSerializer
    permission_classes = [AllowAny]  # For demo; use proper auth in production


class VerificationViewSet(viewsets.ModelViewSet):
    """ViewSet for Verification model"""
    queryset = Verification.objects.all()
    serializer_class = VerificationSerializer
    permission_classes = [AllowAny]  # For demo; use proper auth in production
    lookup_field = 'request_id'
    
    def create(self, request, *args, **kwargs):
        """Create verification from FastAPI"""
        serializer = VerificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        request_id = data['request_id']
        patient_id = data.get('patient_id')
        
        # Get or create patient
        patient = None
        if patient_id:
            patient, _ = Patient.objects.get_or_create(
                patient_id=patient_id,
                defaults={'first_name': '', 'last_name': ''}
            )
        
        # Create verification
        verification = Verification.objects.create(
            request_id=request_id,
            patient=patient,
            input_type=data.get('input_type', 'typed'),
            extracted_text=data.get('extracted_text', ''),
            processing_time=data.get('processing_time', 0.0),
            metadata=data.get('metadata', {})
        )
        
        # Create medications
        medications = []
        for med_data in data['medications']:
            medication, _ = Medication.objects.get_or_create(
                name=med_data['name'],
                defaults={
                    'dosage': med_data.get('dosage', ''),
                    'frequency': med_data.get('frequency', ''),
                    'route': med_data.get('route', ''),
                    'duration': med_data.get('duration', ''),
                    'instructions': med_data.get('instructions', ''),
                    'confidence_score': med_data.get('confidence_score'),
                    'extracted_from': med_data.get('extracted_from', ''),
                    'metadata': med_data.get('metadata', {})
                }
            )
            medications.append(medication)
        
        verification.medications.set(medications)
        
        response_serializer = VerificationSerializer(verification)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """Get verifications for a patient"""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response(
                {'error': 'patient_id parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        patient = get_object_or_404(Patient, patient_id=patient_id)
        verifications = Verification.objects.filter(patient=patient)
        serializer = VerificationSerializer(verifications, many=True)
        return Response(serializer.data)


class ReconciliationViewSet(viewsets.ModelViewSet):
    """ViewSet for Reconciliation model"""
    queryset = Reconciliation.objects.all()
    serializer_class = ReconciliationSerializer
    permission_classes = [AllowAny]  # For demo; use proper auth in production
    
    def create(self, request, *args, **kwargs):
        """Create reconciliation"""
        patient_id = request.data.get('patient_id')
        current_medication_ids = request.data.get('current_medications', [])
        new_medication_ids = request.data.get('new_medications', [])
        
        if not patient_id:
            return Response(
                {'error': 'patient_id required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        patient = get_object_or_404(Patient, patient_id=patient_id)
        current_medications = Medication.objects.filter(id__in=current_medication_ids)
        new_medications = Medication.objects.filter(id__in=new_medication_ids)
        
        # Perform reconciliation
        reconciliation_service = ReconciliationService()
        result = reconciliation_service.reconcile_medications(
            list(current_medications),
            list(new_medications)
        )
        
        # Create reconciliation record
        reconciliation = Reconciliation.objects.create(
            patient=patient,
            processing_time=result['processing_time'],
            conflicts=result['conflicts']
        )
        
        reconciliation.current_medications.set(current_medications)
        reconciliation.new_medications.set(new_medications)
        reconciliation.added_medications.set(result['added'])
        reconciliation.removed_medications.set(result['removed'])
        
        serializer = ReconciliationSerializer(reconciliation)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def with_fastapi(self, request):
        """Perform reconciliation using FastAPI service"""
        patient_id = request.data.get('patient_id')
        current_medications = request.data.get('current_medications', [])
        new_medications = request.data.get('new_medications', [])
        
        if not patient_id:
            return Response(
                {'error': 'patient_id required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            fastapi_client = FastAPIClient()
            # Note: This would need to be in an async context
            # For now, we'll use the local service
            patient = get_object_or_404(Patient, patient_id=patient_id)
            current_meds = Medication.objects.filter(id__in=current_medications)
            new_meds = Medication.objects.filter(id__in=new_medications)
            
            reconciliation_service = ReconciliationService()
            result = reconciliation_service.reconcile_medications(
                list(current_meds),
                list(new_meds)
            )
            
            return Response(result, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error("reconciliation_error", error=str(e))
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

