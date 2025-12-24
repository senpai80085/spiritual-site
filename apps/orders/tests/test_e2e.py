from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.catalog.models import Product, Category
from apps.orders.models import Order, OrderStatus
from apps.notifications.models import Notification
from apps.cart.services import CartService
from core.feature_flags import FEATURES

User = get_user_model()

class EndToEndFlowTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password')
        self.category = Category.objects.create(name='Crystals', slug='crystals')
        self.product = Product.objects.create(
            name='Amethyst',
            slug='amethyst',
            price=100.00,
            stock=10,
            category=self.category,
            is_active=True
        )
        FEATURES['orders'] = True
        FEATURES['payments'] = True

    def test_full_purchase_flow(self):
        # 1. Login
        self.client.login(username='testuser', password='password')

        # 2. Add to Cart
        response = self.client.post(reverse('cart_add', args=[self.product.id]), {'quantity': 2})
        self.assertEqual(response.status_code, 302) # Redirect to cart
        
        # Verify Session Cart
        session = self.client.session
        self.assertIn(str(self.product.id), session['cart'])
        self.assertEqual(session['cart'][str(self.product.id)], 2)

        # 3. Checkout (Place Order + Pay)
        # This view does: create order -> pay -> transition -> clear cart
        response = self.client.post(reverse('checkout'))
        self.assertEqual(response.status_code, 302)
        
        # Follow redirect to success page
        success_url = response.url
        order_id = success_url.split('/')[-2] # /checkout/success/<id>/
        response = self.client.get(success_url)
        self.assertContains(response, 'Order Confirmed!')

        # 4. Verify Order State
        order = Order.objects.get(id=order_id)
        self.assertEqual(order.status, OrderStatus.PAID)
        self.assertEqual(order.total_amount, 200.00) # 2 * 100

        # 5. Verify Notification (Event Registry worked)
        # Payment Success -> Notification Created
        self.assertTrue(Notification.objects.filter(user=self.user, message__contains='Payment successful').exists())
