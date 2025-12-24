from core.events import register, dispatch
from .models import Order

# Example: If we wanted to listen to internal events?
# Or maybe expose a way to react?
# For now, orders just emits.
# User said "Notifications App (Listener-Only)". 
# Orders doesn't need to register listeners unless it listens to payments.
# Let's leave this empty or minimal.
pass
