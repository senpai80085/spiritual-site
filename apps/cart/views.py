from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from .services import CartService
from apps.catalog.models import Product
from apps.coupons.services import CouponService

def cart_detail(request):
    cart = CartService(request.session)
    
    # Get applied coupon from session
    coupon_code = request.session.get('coupon_code')
    applied_coupon = None
    discount_amount = 0
    final_total = cart.get_total_price()
    coupon_error = None
    
    if coupon_code:
        discount_amount, message, applied_coupon = CouponService.apply_coupon(
            coupon_code, 
            cart.get_total_price(),
            request.user if request.user.is_authenticated else None
        )
        if applied_coupon:
            final_total = cart.get_total_price() - discount_amount
        else:
            # Coupon no longer valid, remove it
            del request.session['coupon_code']
            request.session.modified = True
    
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'applied_coupon': applied_coupon,
        'discount_amount': discount_amount,
        'final_total': final_total,
        'coupon_error': coupon_error,
    })

@require_POST
def cart_add(request, product_id):
    cart = CartService(request.session)
    quantity = int(request.POST.get('quantity', 1))
    product = get_object_or_404(Product, id=product_id)
    cart.add(product.id, quantity)
    messages.success(request, f'{product.name} added to cart')
    return redirect('cart_detail')

def cart_remove(request, product_id):
    cart = CartService(request.session)
    cart.remove(product_id)
    messages.info(request, 'Item removed from cart')
    return redirect('cart_detail')

def cart_clear(request):
    cart = CartService(request.session)
    cart.clear()
    # Also clear coupon
    if 'coupon_code' in request.session:
        del request.session['coupon_code']
    messages.info(request, 'Cart cleared')
    return redirect('cart_detail')

def cart_update(request, product_id):
    """Handle quantity changes and duplicate action"""
    cart = CartService(request.session)
    action = request.GET.get('action', 'increase')
    product = get_object_or_404(Product, id=product_id)
    
    current_qty = cart.get_quantity(product_id)
    
    if action == 'increase':
        cart.add(product_id, 1)
    elif action == 'decrease':
        if current_qty > 1:
            cart.add(product_id, -1)
        else:
            cart.remove(product_id)
    elif action == 'duplicate':
        # Double the current quantity
        cart.add(product_id, current_qty)
        messages.success(request, f'{product.name} duplicated')
    
    return redirect('cart_detail')

@require_POST
def apply_coupon(request):
    """Apply a coupon code to the cart"""
    cart = CartService(request.session)
    coupon_code = request.POST.get('coupon_code', '').strip()
    
    if not coupon_code:
        messages.error(request, 'Please enter a coupon code')
        return redirect('cart_detail')
    
    is_valid, message, coupon = CouponService.validate_coupon(
        coupon_code,
        cart.get_total_price(),
        request.user if request.user.is_authenticated else None
    )
    
    if is_valid:
        request.session['coupon_code'] = coupon_code
        request.session.modified = True
        messages.success(request, f'Coupon applied! {coupon.get_discount_display()}')
    else:
        messages.error(request, message)
    
    return redirect('cart_detail')

def remove_coupon(request):
    """Remove applied coupon"""
    if 'coupon_code' in request.session:
        del request.session['coupon_code']
        request.session.modified = True
        messages.info(request, 'Coupon removed')
    return redirect('cart_detail')
