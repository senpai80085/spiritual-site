from django.db import models
from django.conf import settings

class PaymentTransaction(models.Model):
    # Decouple from Orders Model directly?
    # User said "No direct model imports".
    # But usually payments need to know order_id.
    # We will store order_id as string/integer (loose coupling) if we want strict decoupling,
    # or ForeignKey if we accept that Payment module depends on Order module (which was allowed in execution list: Payments depends on orders only).
    # "No cross-app model imports" - Non-negotiable rule.
    # So: order_id = IntegerField (or CharField if UUID).
    
    order_id = models.CharField(max_length=100) 
    transaction_id = models.CharField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    provider = models.CharField(max_length=50) # 'dummy', 'razorpay'
    status = models.CharField(max_length=20) # 'success', 'failed', 'pending'
    created_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField(default=dict) # Store raw response

    def __str__(self):
        return f"{self.provider} - {self.transaction_id} ({self.status})"
