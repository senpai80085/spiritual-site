from django.shortcuts import render
from django.conf import settings
from core.feature_flags import FEATURES
from core.events import dispatch
import requests
import random
import logging

logger = logging.getLogger(__name__)

def get_gita_verse():
    """Fetch a random Bhagavad Gita verse from the API"""
    try:
        # Random chapter (1-18) and verse
        chapter = random.randint(1, 18)
        verse = random.randint(1, 20)  # Most chapters have at least 20 verses
        
        # Using bhagavadgitaapi.in API
        url = f"https://bhagavadgitaapi.in/slok/{chapter}/{verse}/"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            return {
                'chapter': chapter,
                'verse': verse,
                'sanskrit': data.get('slok', ''),
                'transliteration': data.get('transliteration', ''),
                'translation': data.get('tej', {}).get('ht', '') or data.get('spivananda', {}).get('et', ''),
                'author': data.get('tej', {}).get('author', 'Swami Tejomayananda') if data.get('tej') else 'Swami Sivananda'
            }
    except Exception as e:
        logger.warning(f"Failed to fetch Gita verse: {e}")
    
    # Fallback verses if API fails
    fallback_verses = [
        {
            'chapter': 2, 'verse': 47,
            'sanskrit': 'कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।',
            'translation': 'You have the right to work only but never to its fruits.',
            'author': 'Bhagavad Gita'
        },
        {
            'chapter': 2, 'verse': 14,
            'sanskrit': 'मात्रास्पर्शास्तु कौन्तेय शीतोष्णसुखदुःखदाः।',
            'translation': 'The contacts of the senses with their objects, which give rise to cold and heat, pleasure and pain, come and go; they are impermanent.',
            'author': 'Bhagavad Gita'
        },
        {
            'chapter': 4, 'verse': 7,
            'sanskrit': 'यदा यदा हि धर्मस्य ग्लानिर्भवति भारत।',
            'translation': 'Whenever there is a decline in righteousness and an increase in unrighteousness, I manifest Myself.',
            'author': 'Bhagavad Gita'
        },
        {
            'chapter': 9, 'verse': 22,
            'sanskrit': 'अनन्याश्चिन्तयन्तो मां ये जनाः पर्युपासते।',
            'translation': 'To those who worship Me alone, thinking of no other, I secure what they need and preserve what they have.',
            'author': 'Bhagavad Gita'
        },
    ]
    return random.choice(fallback_verses)

def home(request):
    context = {
        'FEATURES': FEATURES
    }
    
    # Get Bhagavad Gita verse
    context['gita_verse'] = get_gita_verse()
    
    # Get featured products
    if FEATURES.get('catalog'):
        from apps.catalog.models import FeaturedProduct
        context['featured_products'] = FeaturedProduct.objects.filter(
            is_active=True, 
            product__is_active=True
        ).select_related('product')[:8]
    
    # Fire event for quotes widget etc.
    if FEATURES.get('quotes'):
        dispatch("page_render_requested", {'page': 'home', 'context': context})

    return render(request, 'home.html', context)
