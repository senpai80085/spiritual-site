from django.contrib import admin
from core.feature_flags import FEATURES

if FEATURES.get("payments", True):
    from .models import PaymentTransaction
    
    class PaymentAdmin(admin.ModelAdmin):
        list_display = ['transaction_id', 'order_id', 'amount', 'status', 'created_at']
        list_filter = ['status', 'provider']

    admin.site.register(PaymentTransaction, PaymentAdmin)
