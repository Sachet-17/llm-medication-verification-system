"""
Django models for medication verification
"""
from django.db import models
from django.utils import timezone
import json


class Patient(models.Model):
    """Patient model"""
    patient_id = models.CharField(max_length=100, unique=True, db_index=True)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.patient_id} - {self.first_name} {self.last_name}"


class Medication(models.Model):
    """Medication model"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('conflict', 'Conflict'),
        ('invalid', 'Invalid'),
    ]
    
    name = models.CharField(max_length=200, db_index=True)
    generic_name = models.CharField(max_length=200, blank=True)
    dosage = models.CharField(max_length=100, blank=True)
    frequency = models.CharField(max_length=100, blank=True)
    route = models.CharField(max_length=50, blank=True)
    duration = models.CharField(max_length=100, blank=True)
    instructions = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    confidence_score = models.FloatField(null=True, blank=True)
    extracted_from = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.dosage}"


class Verification(models.Model):
    """Medication verification record"""
    request_id = models.CharField(max_length=100, unique=True, db_index=True)
    patient = models.ForeignKey(Patient, on_delete=models.SET_NULL, null=True, blank=True, related_name='verifications')
    input_type = models.CharField(max_length=50)
    extracted_text = models.TextField(blank=True)
    processing_time = models.FloatField()
    accuracy_score = models.FloatField(null=True, blank=True)
    medications = models.ManyToManyField(Medication, related_name='verifications')
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Verification {self.request_id}"


class Reconciliation(models.Model):
    """Medication reconciliation record"""
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reconciliations')
    current_medications = models.ManyToManyField(Medication, related_name='current_reconciliations')
    new_medications = models.ManyToManyField(Medication, related_name='new_reconciliations')
    added_medications = models.ManyToManyField(Medication, related_name='added_reconciliations', blank=True)
    removed_medications = models.ManyToManyField(Medication, related_name='removed_reconciliations', blank=True)
    conflicts = models.JSONField(default=list, blank=True)
    processing_time = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Reconciliation for {self.patient} - {self.created_at}"

