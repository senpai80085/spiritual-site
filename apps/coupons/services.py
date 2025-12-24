from decimal import Decimal
from typing import Tuple, Optional
from .models import Coupon, CouponUsage


class CouponError(Exception):
    """Custom exception for coupon validation errors"""
    pass


class CouponService:
    """Service class for coupon operations"""
    
    @staticmethod
    def validate_coupon(code: str, order_total: Decimal, user=None) -> Tuple[bool, str, Optional[Coupon]]:
        """
        Validate a coupon code.
        Returns: (is_valid, message, coupon_object)
        """
        try:
            coupon = Coupon.objects.get(code__iexact=code.strip())
        except Coupon.DoesNotExist:
            return False, "Invalid coupon code", None
        
        if not coupon.is_valid():
            if not coupon.is_active:
                return False, "This coupon is no longer active", None
            return False, "This coupon has expired", None
        
        if order_total < coupon.min_order_amount:
            return False, f"Minimum order of ₹{coupon.min_order_amount} required", None
        
        # Check per-user limit
        if user and user.is_authenticated and coupon.max_uses_per_user > 0:
            user_usage_count = CouponUsage.objects.filter(coupon=coupon, user=user).count()
            if user_usage_count >= coupon.max_uses_per_user:
                return False, "You've already used this coupon", None
        
        return True, "Coupon applied successfully", coupon
    
    @staticmethod
    def apply_coupon(code: str, order_total: Decimal, user=None) -> Tuple[Decimal, str, Optional[Coupon]]:
        """
        Apply a coupon and calculate discount.
        Returns: (discount_amount, message, coupon_object)
        """
        is_valid, message, coupon = CouponService.validate_coupon(code, order_total, user)
        
        if not is_valid:
            return Decimal('0'), message, None
        
        discount = coupon.calculate_discount(order_total)
        return Decimal(discount), message, coupon
    
    @staticmethod
    def record_usage(coupon: Coupon, user, order_id: int = None):
        """Record coupon usage after successful order"""
        CouponUsage.objects.create(
            coupon=coupon,
            user=user,
            order_id=order_id
        )
        
        # Increment total usage counter
        coupon.times_used += 1
        coupon.save(update_fields=['times_used'])
    
    @staticmethod
    def get_discount_display(coupon: Coupon) -> str:
        """Get human-readable discount description"""
        return coupon.get_discount_display()
