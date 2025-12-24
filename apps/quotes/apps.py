from django.apps import AppConfig

class QuotesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.quotes'

    def ready(self):
        # Conditionally load signals/admin if FEATURE_QUOTES is True
        # But AppConfig is loaded early, so we might just register signals here
        # and let the signal handler check the flag or context.
        # However, plan said "Modules read flags before loading URLs/signals"
        from core.feature_flags import FEATURES
        if FEATURES.get("quotes"):
            import apps.quotes.signals # noqa
