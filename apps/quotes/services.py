from datetime import date
from .models import Quote
import random

class QuoteService:
    @staticmethod
    def get_today_quote() -> Quote:
        """
        Priority Logic:
        1. Scheduled for today
        2. Admin pinned (High Priority > 0) ? - We serve highest priority active
        3. Random active
        """
        today = date.today()
        
        # 1. Scheduled for today
        scheduled = Quote.objects.filter(is_active=True, scheduled_for=today).order_by('-priority', '-created_at').first()
        if scheduled:
            return scheduled
        
        # 2. Highest Priority Active (non-scheduled or past scheduled but still active?)
        # Let's say we just pick from active pool, biased by priority.
        # Simple fallback: Random active
        
        # Optimization: Cached in Redis? (TODO: Add caching wrapper later)
        
        # Random fallback
        count = Quote.objects.filter(is_active=True).count()
        if count == 0:
            return None
            
        random_index = random.randint(0, count - 1)
        return Quote.objects.filter(is_active=True)[random_index]
