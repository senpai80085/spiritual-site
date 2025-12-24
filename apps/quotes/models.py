from django.db import models
from django.utils.translation import gettext_lazy as _

class Quote(models.Model):
    text = models.TextField()
    author = models.CharField(max_length=255)
    category = models.CharField(max_length=100, blank=True)
    language = models.CharField(max_length=10, default='en')
    is_active = models.BooleanField(default=True)
    scheduled_for = models.DateField(null=True, blank=True, help_text="Date this quote is scheduled to be the Quote of the Day")
    priority = models.IntegerField(default=0, help_text="Higher priority gets picked if multiple are scheduled/active")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.author} - {self.text[:30]}..."
