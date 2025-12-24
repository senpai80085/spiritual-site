from django.contrib import admin
from core.feature_flags import FEATURES

if FEATURES.get("catalog", True):
    from . import admin_registry
    admin_registry.register(admin.site)
