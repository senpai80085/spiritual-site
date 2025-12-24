from django.contrib import admin
from .models import Quote

class QuoteAdmin(admin.ModelAdmin):
    list_display = ['author', 'text', 'scheduled_for', 'priority', 'is_active']
    list_filter = ['is_active', 'scheduled_for']
    search_fields = ['text', 'author']

def register(admin_site):
    if not admin_site.is_registered(Quote):
        admin_site.register(Quote, QuoteAdmin)
