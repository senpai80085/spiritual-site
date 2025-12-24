from core.events import register
from .services import QuoteService

def inject_quote_into_context(payload):
    page = payload.get('page')
    context = payload.get('context')
    
    if page == 'home' and context is not None:
        quote = QuoteService.get_today_quote()
        if quote:
            context['quote_of_the_day'] = quote

# Register the handler
register("page_render_requested", inject_quote_into_context)
