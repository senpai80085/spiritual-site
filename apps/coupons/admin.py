from django.contrib import admin
from .models import Coupon, CouponUsage

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value', 'min_order_amount', 'times_used', 'max_uses', 'valid_until', 'is_active']
    list_filter = ['is_active', 'discount_type', 'valid_from', 'valid_until']
    search_fields = ['code', 'description']
    readonly_fields = ['times_used', 'created_at']
    
    fieldsets = (
        (None, {
            'fields': ('code', 'description', 'is_active')
        }),
        ('Discount Settings', {
            'fields': ('discount_type', 'discount_value', 'max_discount_amount')
        }),
        ('Restrictions', {
            'fields': ('min_order_amount', 'max_uses', 'max_uses_per_user')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Statistics', {
            'fields': ('times_used', 'created_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['coupon', 'user', 'used_at', 'order_id']
    list_filter = ['coupon', 'used_at']
    search_fields = ['coupon__code', 'user__username']
