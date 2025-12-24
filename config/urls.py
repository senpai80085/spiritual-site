from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.feature_flags import FEATURES
from core.views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
]

# Modular URL registration
# We could do this auto-magically, but explicit is better.

if FEATURES.get("quotes"):
    urlpatterns += [path('api/quotes/', include('apps.quotes.urls'))]

if FEATURES.get("catalog"):
    urlpatterns += [path('shop/', include('apps.catalog.urls'))]

if FEATURES.get("orders"):
    urlpatterns += [path('api/orders/', include('apps.orders.urls'))]
    # Cart is part of the ecommerce flow, usually enabled with orders
    urlpatterns += [path('cart/', include('apps.cart.urls'))]
    urlpatterns += [path('checkout/', include('apps.orders.urls'))] # We might move checkout views to orders or cart? 
    # Usually checkout is in orders. Let's assume we implement checkout view in orders.
    # But wait, 'apps.orders.urls' currently has API prefix in config/urls.py 'api/orders/'
    # The prompt user asked for full functionality. A checkout PAGE is different from API.
    # We should probably expose non-api urls for orders if we are doing server side templates.

# Auth - put custom accounts URLs first so they take precedence
urlpatterns += [
    path('accounts/', include('apps.accounts.urls')),  # logout, register, profile
    path('accounts/', include('django.contrib.auth.urls')),  # login, password reset
]

if FEATURES.get("payments"):
    urlpatterns += [path('api/payments/', include('apps.payments.urls'))]

if FEATURES.get("content"):
    urlpatterns += [path('pages/', include('apps.content.urls'))]
    
if FEATURES.get("reviews"):
    urlpatterns += [path('reviews/', include('apps.reviews.urls'))]

from django.views.static import serve
from django.urls import re_path
from core.health import health_check

# Health check endpoint
urlpatterns += [path('health/', health_check, name='health_check')]

# Serve media files in both debug and production (since we don't have Nginx here)
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {
        'document_root': settings.MEDIA_ROOT,
    }),
]

# Custom error handlers
handler404 = 'core.error_handlers.custom_404'
handler500 = 'core.error_handlers.custom_500'
