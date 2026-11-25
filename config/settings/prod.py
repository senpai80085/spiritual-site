"""
Production settings for spiritual_store project.
"""
from .base import *
import os

# Add CSP middleware to MIDDLEWARE list
MIDDLEWARE.insert(1, 'csp.middleware.CSPMiddleware')

# Content Security Policy Configuration
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'", "https://fonts.googleapis.com")
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'", "https://fonts.googleapis.com")
CSP_FONT_SRC = ("'self'", "https://fonts.gstatic.com")
CSP_IMG_SRC = ("'self'", "data:", "https:")
CSP_CONNECT_SRC = ("'self'",)

# Security - Strict DEBUG mode
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# Validate required environment variables
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY or SECRET_KEY == 'django-insecure-core-secret-key-change-me':
    raise ValueError("SECRET_KEY environment variable must be set to a secure value in production")

# ALLOWED_HOSTS configuration (allow * for local network testing)
ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', '').split(',') if h.strip()]
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['*']  # Fallback for local testing

# PostgreSQL with connection pooling
if os.environ.get('DB_NAME') and os.environ.get('DB_HOST'):
    DATABASES['default'] = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'CONN_MAX_AGE': 600,  # 10 minutes connection pooling
        'OPTIONS': {
            'connect_timeout': 10,
            'sslmode': 'require',
        }
    }
else:
    raise ValueError("Database environment variables (DB_NAME, DB_HOST) must be set in production")

# Security Headers
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'

# Cookies security (only enforce HTTPS cookies if not localhost)
is_localhost = any('localhost' in host or '127.0.0.1' in host for host in ALLOWED_HOSTS)
if not is_localhost:
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',')
    if origin.strip()
]

# Payment provider (real Razorpay in production)
PAYMENT_PROVIDER_CLASS = os.environ.get(
    'PAYMENT_PROVIDER_CLASS',
    'apps.payments.providers.RazorpayProvider'
)

# Razorpay configuration validation
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET')

if PAYMENT_PROVIDER_CLASS == 'apps.payments.providers.RazorpayProvider':
    if not RAZORPAY_KEY_ID or RAZORPAY_KEY_ID == 'needs_real_key':
        raise ValueError("RAZORPAY_KEY_ID must be set for production payment processing")
    if not RAZORPAY_KEY_SECRET or RAZORPAY_KEY_SECRET == 'needs_real_key':
        raise ValueError("RAZORPAY_KEY_SECRET must be set for production payment processing")
