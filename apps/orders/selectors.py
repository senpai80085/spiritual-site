from .models import Order
from typing import List

class OrderSelector:
    @staticmethod
    def get_user_orders(user) -> List[Order]:
        return list(Order.objects.filter(user=user).prefetch_related('items').order_by('-created_at'))

    @staticmethod
    def get_order_by_id(order_id: int) -> Order:
        try:
            return Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return None
