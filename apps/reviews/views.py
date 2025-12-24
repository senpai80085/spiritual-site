from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import ReviewForm
from apps.catalog.models import Product

@login_required
@require_POST
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.product = product
        # Check uniqueness manually/update?
        # Model has unique_together. user+product.
        # This will raise IntegrityError if dup. To handle gracefully:
        from django.db import IntegrityError
        try:
            review.save()
        except IntegrityError:
            pass # Or message user "You already reviewed this"
    
    return redirect('product_detail', slug=product.slug)
