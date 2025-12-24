from django.core.checks import Warning, register
from core.feature_flags import FEATURES

@register()
def check_orders_feature(app_configs, **kwargs):
    errors = []
    if not FEATURES.get("orders"):
        errors.append(
            Warning(
                'Orders feature is disabled.',
                hint='Enable "orders" in core.feature_flags.FEATURES to use this module.',
                id='orders.W001',
            )
        )
    return errors
