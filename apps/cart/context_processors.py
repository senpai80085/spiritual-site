from .services import CartService

def cart_processor(request):
    return {'cart': CartService(request.session)}
