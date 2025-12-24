from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from decimal import Decimal
from .services import OrderService
from apps.cart.services import CartService
from apps.payments.services import PaymentService
from apps.payments.exceptions import PaymentFailed
from apps.coupons.services import CouponService
from .models import Order
import logging

logger = logging.getLogger(__name__)

@login_required
def checkout(request):
    cart = CartService(request.session)
    if len(cart) == 0:
        return redirect('cart_detail')
    
    # Check if using Razorpay
    use_razorpay = settings.PAYMENT_PROVIDER_CLASS == 'apps.payments.providers.RazorpayProvider'
    razorpay_key_id = getattr(settings, 'RAZORPAY_KEY_ID', None)
    razorpay_key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', None)
    
    # Calculate totals with coupon
    subtotal = cart.get_total_price()
    discount_amount = Decimal('0')
    applied_coupon = None
    coupon_code = request.session.get('coupon_code')
    
    if coupon_code:
        discount_amount, _, applied_coupon = CouponService.apply_coupon(
            coupon_code, subtotal, request.user
        )
    
    final_total = subtotal - discount_amount
    
    context = {
        'cart': cart,
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'applied_coupon': applied_coupon,
        'final_total': final_total,
    }
    
    if request.method == 'POST':
        user = request.user
        items = []
        for item in cart.get_items():
            items.append({
                'product_id': item['product'].id,
                'product_name': item['product'].name,
                'quantity': item['quantity'],
                'price': item['product'].price
            })
        
        try:
            # Handle Razorpay payment verification
            if use_razorpay and request.POST.get('razorpay_payment_id'):
                import razorpay
                
                client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))
                params_dict = {
                    'razorpay_order_id': request.POST.get('razorpay_order_id'),
                    'razorpay_payment_id': request.POST.get('razorpay_payment_id'),
                    'razorpay_signature': request.POST.get('razorpay_signature')
                }
                
                try:
                    client.utility.verify_payment_signature(params_dict)
                    logger.info(f"Payment verified: {params_dict['razorpay_payment_id']}")
                except razorpay.errors.SignatureVerificationError:
                    messages.error(request, "Payment verification failed. Please try again.")
                    return render(request, 'orders/checkout.html', context)
                
                # Create order with discount applied
                order = OrderService.create_order(user, items, discount=discount_amount)
                OrderService.transition(order, 'PAID')
                
                # Record coupon usage
                if applied_coupon:
                    CouponService.record_usage(applied_coupon, user, order.id)
                    del request.session['coupon_code']
                
                cart.clear()
                messages.success(request, "Payment successful! Order placed.")
                return redirect('order_success', order_id=order.id)
            
            else:
                # Dummy provider flow
                order = OrderService.create_order(user, items, discount=discount_amount)
                payment_service = PaymentService()
                payment_service.pay(order, order.total_amount)
                OrderService.transition(order, 'PAID')
                
                # Record coupon usage
                if applied_coupon:
                    CouponService.record_usage(applied_coupon, user, order.id)
                    del request.session['coupon_code']
                
                cart.clear()
                messages.success(request, "Order placed successfully!")
                return redirect('order_success', order_id=order.id)
                
        except PaymentFailed as e:
            messages.error(request, f"Payment failed: {str(e)}")
        except Exception as e:
            logger.exception(f"Checkout error: {e}")
            messages.error(request, f"Order error: {str(e)}")
    
    # GET request - prepare checkout page
    if use_razorpay and razorpay_key_id and razorpay_key_secret:
        try:
            import razorpay
            client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))
            
            # Use final total (after discount) for payment
            amount_paise = int(final_total * 100)
            
            order_data = {
                "amount": amount_paise,
                "currency": "INR",
                "receipt": f"order_{request.user.id}",
            }
            
            razorpay_order = client.order.create(data=order_data)
            
            context.update({
                'razorpay_order_id': razorpay_order['id'],
                'razorpay_key_id': razorpay_key_id,
                'razorpay_amount': amount_paise,
            })
            logger.info(f"Razorpay order created: {razorpay_order['id']}")
            
        except Exception as e:
            logger.exception(f"Razorpay order creation failed: {e}")
            messages.warning(request, "Payment gateway temporarily unavailable. Using demo mode.")
            
    return render(request, 'orders/checkout.html', context)

@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/success.html', {'order': order})

@login_required
def order_history(request):
    orders = request.user.orders.all().order_by('-created_at')
    return render(request, 'orders/history.html', {'orders': orders})
