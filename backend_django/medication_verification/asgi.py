"""
ASGI config for medication verification project
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medication_verification.settings')

application = get_asgi_application()

