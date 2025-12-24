from django.contrib import admin
from core.feature_flags import FEATURES

# Only register if feature is enabled
if FEATURES.get("orders", True):
    from . import admin_registry
    admin_registry.register(admin.site)
