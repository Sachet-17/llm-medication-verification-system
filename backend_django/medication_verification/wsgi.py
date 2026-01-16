"""
WSGI config for medication verification project
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medication_verification.settings')

application = get_wsgi_application()

