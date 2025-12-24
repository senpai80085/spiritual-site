from django.db import models
from django.utils import timezone

class Coupon(models.Model):
    """
    Discount coupon model for e-commerce promotions.
    Supports percentage and fixed amount discounts.
    """
    DISCOUNT_TYPES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]
    
    code = models.CharField(max_length=50, unique=True, db_index=True)
    description = models.TextField(blank=True, help_text='Internal description for admin')
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, help_text='Percentage (0-100) or fixed amount in ₹')
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text='Minimum order value to apply coupon')
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text='Maximum discount cap (for percentage discounts)')
    max_uses = models.PositiveIntegerField(default=0, help_text='Maximum total uses. 0 = unlimited')
    max_uses_per_user = models.PositiveIntegerField(default=1, help_text='Max uses per user')
    times_used = models.PositiveIntegerField(default=0)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.code} ({self.get_discount_display()})"
    
    def get_discount_display(self):
        if self.discount_type == 'percentage':
            return f"{self.discount_value}% off"
        return f"₹{self.discount_value} off"
    
    def is_valid(self):
        """Check if coupon is currently valid"""
        now = timezone.now()
        if not self.is_active:
            return False
        if now < self.valid_from or now > self.valid_until:
            return False
        if self.max_uses > 0 and self.times_used >= self.max_uses:
            return False
        return True
    
    def calculate_discount(self, order_total):
        """Calculate the discount amount for a given order total"""
        if order_total < self.min_order_amount:
            return 0
        
        if self.discount_type == 'percentage':
            discount = (order_total * self.discount_value) / 100
            # Apply cap if set
            if self.max_discount_amount:
                discount = min(discount, self.max_discount_amount)
        else:
            discount = self.discount_value
        
        # Discount can't exceed order total
        return min(discount, order_total)


class CouponUsage(models.Model):
    """Tracks coupon usage per user for limiting uses_per_user"""
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)
    order_id = models.PositiveIntegerField(null=True, blank=True)
    
    class Meta:
        ordering = ['-used_at']
