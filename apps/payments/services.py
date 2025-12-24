from django.conf import settings
from decimal import Decimal
from .providers import DummyProvider, RazorpayProvider
from .models import PaymentTransaction
from .exceptions import PaymentFailed
from core.events import dispatch

def get_provider():
    if getattr(settings, 'DEBUG', True):
        return DummyProvider()
    return RazorpayProvider()

class PaymentService:
    def pay(self, order, amount: Decimal):
        provider = get_provider()
        
        # Create transaction record first? Or after?
        # Ideally we might want a record of attempt.
        txn = PaymentTransaction.objects.create(
            order_id=str(order.id),
            transaction_id=f"txn_{order.id}", # Placeholder
            amount=amount,
            provider=provider.__class__.__name__,
            status='pending'
        )
        
        success = provider.charge(amount, {"order_id": order.id})

        if success:
            txn.status = 'success'
            txn.save()
            dispatch("payment_success", {"order_id": order.id, "transaction_id": txn.transaction_id})
            return True
        else:
            txn.status = 'failed'
            txn.save()
            dispatch("payment_failed", {"order_id": order.id, "reason": "Charge failed"})
            raise PaymentFailed("Payment failed")
