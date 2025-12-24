from core.events import register
from .models import Notification
from apps.accounts.models import User

class NotificationService:
    @staticmethod
    def create(user_id, message):
        # We need a user object. In a real app we might fetch it.
        # Check if user_id is int or object.
        # The payload usually sends IDs to avoid serialization issues.
        try:
            user = User.objects.get(id=user_id)
            Notification.objects.create(user=user, message=message)
        except User.DoesNotExist:
            pass # soft fail

def on_payment_success(payload):
    # Payload has order_id, maybe we need to find the user from order?
    # Or order service should emit user_id too?
    # Current orders service emit: "order_created" -> order_id, user_id.
    # Payments emit "payment_success" -> order_id.
    # We'd need to fetch order to get user.
    # For now, let's assume we fetch order.
    from apps.orders.models import Order
    order_id = payload.get('order_id')
    try:
        order = Order.objects.get(id=order_id)
        NotificationService.create(order.user.id, f"Payment successful for Order #{order_id}")
    except Order.DoesNotExist:
        pass

# Register listeners
register("payment_success", on_payment_success)
