from django.contrib import admin
from .models import Category, Product, FeaturedProduct

class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'is_active']
    list_filter = ['is_active', 'category']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}

class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}

class FeaturedProductAdmin(admin.ModelAdmin):
    list_display = ['product', 'title', 'display_order', 'is_active', 'created_at']
    list_filter = ['is_active']
    list_editable = ['display_order', 'is_active']
    search_fields = ['product__name', 'title', 'subtitle']
    autocomplete_fields = ['product']
    ordering = ['display_order']

def register(admin_site):
    if not admin_site.is_registered(Category):
        admin_site.register(Category, CategoryAdmin)
    if not admin_site.is_registered(Product):
        admin_site.register(Product, ProductAdmin)
    if not admin_site.is_registered(FeaturedProduct):
        admin_site.register(FeaturedProduct, FeaturedProductAdmin)
