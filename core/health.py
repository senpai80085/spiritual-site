"""
Health check endpoint for monitoring service status.
"""
from django.http import JsonResponse
from django.db import connections
from django.db.utils import OperationalError


def health_check(request):
    """
    Extended health check supporting multiple services.
    Returns JSON with status of critical services.
    """
    checks = {
        'status': 'healthy',
        'services': {}
    }
    
    # Database connectivity check
    try:
        conn = connections['default']
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
        checks['services']['database'] = 'connected'
    except OperationalError as e:
        checks['services']['database'] = 'disconnected'
        checks['status'] = 'unhealthy'
    except Exception as e:
        checks['services']['database'] = 'error'
        checks['status'] = 'unhealthy'
    
    # Cache check (skipped - not implemented yet)
    checks['services']['cache'] = 'skipped'
    
    # Payment gateway check (skipped - would require API call)
    checks['services']['payment_gateway'] = 'skipped'
    
    # Return appropriate HTTP status code
    status_code = 200 if checks['status'] == 'healthy' else 503
    return JsonResponse(checks, status=status_code)
