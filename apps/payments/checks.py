from django.core.checks import Warning, register
from core.feature_flags import FEATURES

@register()
def check_payments_feature(app_configs, **kwargs):
    if not FEATURES.get("payments"):
        return [Warning('Payments feature is disabled.', id='payments.W001')]
    return []
