from django.conf import settings
from apps.catalog.models import Product

class CartService:
    SESSION_KEY = "cart"

    def __init__(self, session):
        self.session = session
        cart = self.session.get(self.SESSION_KEY)
        if not cart:
            cart = self.session[self.SESSION_KEY] = {}
        self.cart = cart

    def add(self, product_id: int, quantity: int = 1):
        product_id = str(product_id)
        if product_id in self.cart:
            self.cart[product_id] += quantity
        else:
            self.cart[product_id] = quantity
        self.save()

    def remove(self, product_id: int):
        product_id = str(product_id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        del self.session[self.SESSION_KEY]
        self.save()

    def save(self):
        self.session.modified = True
    
    def get_items(self):
        """
        Returns list of dicts: {'product': Product, 'quantity': int, 'total_price': Decimal}
        """
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        items = []
        for product in products:
            qty = self.cart[str(product.id)]
            items.append({
                'product': product,
                'quantity': qty,
                'total_price': product.price * qty
            })
        return items

    def get_total_price(self):
        return sum(item['total_price'] for item in self.get_items())
    
    def get_quantity(self, product_id: int) -> int:
        """Get quantity of a specific product in cart"""
        return self.cart.get(str(product_id), 0)

    def __len__(self):
        return sum(self.cart.values())
