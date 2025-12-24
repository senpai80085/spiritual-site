from django.core.management.base import BaseCommand
from apps.content.models import Page
from apps.catalog.models import Category, Product

class Command(BaseCommand):
    help = 'Seeds initial content for the store'

    def handle(self, *args, **options):
        # 1. Pages
        about, _ = Page.objects.get_or_create(
            slug='about-us',
            defaults={
                'title': 'About Us',
                'body': 'Welcome to Spiritual Store. We are dedicated to bringing peace and harmony to your life through our carefully curated collection of spiritual items.'
            }
        )
        
        terms, _ = Page.objects.get_or_create(
            slug='terms',
            defaults={
                'title': 'Terms & Conditions',
                'body': '1. Be kind.\n2. Shop with intention.\n3. All sales final unless bad energy detected.'
            }
        )
        self.stdout.write(self.style.SUCCESS(f'Seeded pages: {about}, {terms}'))

        # 2. Categories
        incense, _ = Category.objects.get_or_create(name='Incense', slug='incense')
        crystals, _ = Category.objects.get_or_create(name='Crystals', slug='crystals')
        books, _ = Category.objects.get_or_create(name='Books', slug='books')
        
        # 3. Products
        p1, _ = Product.objects.get_or_create(
            slug='sandalwood-incense',
            defaults={
                'name': 'Sandalwood Incense',
                'description': 'Pure sandalwood scent for deep meditation.',
                'price': 150.00,
                'stock': 100,
                'category': incense,
                'is_active': True
            }
        )
        
        p2, _ = Product.objects.get_or_create(
            slug='rose-quartz',
            defaults={
                'name': 'Rose Quartz',
                'description': 'The stone of unconditional love.',
                'price': 450.00,
                'stock': 20,
                'category': crystals,
                'is_active': True
            }
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded initial content.'))
