from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.catalog.models import Product, Category
from apps.reviews.models import Review
from core.feature_flags import FEATURES

User = get_user_model()

class ReviewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='reviewer', password='password')
        self.category = Category.objects.create(name='Crystals', slug='crystals')
        self.product = Product.objects.create(name='Quartz', slug='quartz', price=10, category=self.category)
        FEATURES['reviews'] = True

    def test_add_review(self):
        self.client.login(username='reviewer', password='password')
        url = reverse('add_review', args=[self.product.id])
        
        # Post review
        response = self.client.post(url, {'rating': 5, 'comment': 'Amazing energy!'})
        self.assertEqual(response.status_code, 302) # Redirects back to product
        
        # Verify DB
        self.assertTrue(Review.objects.filter(product=self.product, user=self.user, rating=5).exists())
        
        # Verify rendered on page
        response = self.client.get(reverse('product_detail', args=[self.product.slug]))
        self.assertContains(response, 'Amazing energy!')
