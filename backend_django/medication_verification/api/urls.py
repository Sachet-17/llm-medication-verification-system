"""
URL routing for medication verification API
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from medication_verification.api import views

router = DefaultRouter()
router.register(r'patients', views.PatientViewSet, basename='patient')
router.register(r'medications', views.MedicationViewSet, basename='medication')
router.register(r'verifications', views.VerificationViewSet, basename='verification')
router.register(r'reconciliations', views.ReconciliationViewSet, basename='reconciliation')

urlpatterns = [
    path('', include(router.urls)),
]

