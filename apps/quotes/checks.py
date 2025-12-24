from django.core.checks import Warning, register
from core.feature_flags import FEATURES

@register()
def check_quotes_feature(app_configs, **kwargs):
    if not FEATURES.get("quotes"):
        return [Warning('Quotes feature is disabled.', id='quotes.W001')]
    return []
