"""
Development settings for spiritual_store project.
"""
from .base import *

DEBUG = True
ALLOWED_HOSTS = ['*']

# SECRET_KEY only needs to be set via env var in production
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-dev-key-not-for-production')

# Use console-only logging in dev for cleaner output
LOGGING['root']['handlers'] = ['console']
LOGGING['loggers']['django']['handlers'] = ['console']
LOGGING['loggers']['apps']['handlers'] = ['console']

# Dummy payment provider for development
PAYMENT_PROVIDER_CLASS = 'apps.payments.providers.DummyProvider'

# Disable CORS restrictions in dev
CORS_ALLOW_ALL_ORIGINS = True
