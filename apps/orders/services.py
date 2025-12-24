from django.db import transaction
from django.core.exceptions import ValidationError
from decimal import Decimal
from typing import List, Dict, Any
from .models import Order, OrderStatus, OrderItem
from core.events import dispatch

class InvalidOrderTransition(Exception):
    pass

class OrderService:
    VALID_TRANSITIONS = {
        OrderStatus.CREATED: [OrderStatus.PAID, OrderStatus.CANCELLED],
        OrderStatus.PAID: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
        OrderStatus.SHIPPED: [OrderStatus.COMPLETED],
        OrderStatus.COMPLETED: [],
        OrderStatus.CANCELLED: [],
    }

    @staticmethod
    @transaction.atomic
    def create_order(user, items: List[Dict[str, Any]], discount: Decimal = None) -> Order:
        total_amount = Decimal('0.00')
        for item in items:
            total_amount += Decimal(str(item['price'])) * item['quantity']
        
        # Apply discount if provided
        if discount:
            total_amount = max(total_amount - discount, Decimal('0'))

        order = Order.objects.create(
            user=user,
            total_amount=total_amount,
            status=OrderStatus.CREATED
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product_id=item['product_id'],
                product_name=item['product_name'],
                quantity=item['quantity'],
                price=item['price']
            )

        dispatch("order_created", {"order_id": order.id, "user_id": user.id})
        return order

    @staticmethod
    @transaction.atomic
    def transition(order: Order, to_state: str):
        # Allow passing string or Enum
        if hasattr(to_state, 'value'): 
            to_state = to_state.value
            
        # Current status is also stored as string in CharField, typically matched against Enum
        current_state = order.status
        
        # Check valid transitions
        # We need to ensure we match the keys in VALID_TRANSITIONS which are Enums
        # Helper to find enum from value? 
        # Actually VALID_TRANSITIONS keys are OrderStatus members. `order.status` might be 'CREATED'.
        # Let's normalize.
        
        try:
            current_enum = OrderStatus(current_state)
        except ValueError:
            # Should not happen if DB is consistent
            raise InvalidOrderTransition(f"Current state {current_state} is invalid")

        try:
            target_enum = OrderStatus(to_state)
        except ValueError:
             raise InvalidOrderTransition(f"Target state {to_state} is invalid")
             
        if target_enum not in OrderService.VALID_TRANSITIONS.get(current_enum, []):
            raise InvalidOrderTransition(f"Cannot transition from {current_state} to {to_state}")

        order.status = target_enum
        order.save(update_fields=['status', 'updated_at'])

        dispatch(f"order_{to_state.lower()}", {"order_id": order.id})
