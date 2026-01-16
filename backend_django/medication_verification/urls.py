"""
Main URL configuration for medication verification project
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('medication_verification.urls')),
]
