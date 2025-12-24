from django.core.checks import Warning, register
from core.feature_flags import FEATURES

@register()
def check_catalog_feature(app_configs, **kwargs):
    if not FEATURES.get("catalog"):
        return [Warning('Catalog feature is disabled.', id='catalog.W001')]
    return []
