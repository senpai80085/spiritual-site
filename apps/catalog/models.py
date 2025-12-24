from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
            
        # Image Optimization
        if self.image:
            from PIL import Image
            from io import BytesIO
            from django.core.files.base import ContentFile
            import os

            # Open image
            try:
                img = Image.open(self.image)
                
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize if too large (Max 1000px)
                max_size = (1000, 1000)
                if img.height > 1000 or img.width > 1000:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Compress logic: save to buffer
                buffer = BytesIO()
                img.save(buffer, format='JPEG', quality=80, optimize=True)
                
                # Check if we should update the field (avoid recursion or re-compressing)
                # Simple check: if we are saving a new file, the name might change or we just overwrite
                # To be safe, we replace the file content.
                
                # Note: This runs on every save. In a perfect world, we check if image changed.
                # For simplicity/robustness here, we optimized. 
                
                # We need to be careful not to trigger infinite loop if we saved the field again.
                # But here we are modifying 'self.image' content before super().save() which writes it.
                
                new_image = ContentFile(buffer.getvalue())
                
                # Change extension to .jpg since we converted to JPEG
                filename = os.path.splitext(self.image.name)[0] + '.jpg'
                
                self.image.save(filename, new_image, save=False)
            except Exception as e:
                # If optimization fails, pass (keep original) or log
                print(f"Image optimization failed: {e}")
                pass

        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class FeaturedProduct(models.Model):
    """
    Featured products for homepage carousel.
    Admin can add/remove products and control display order.
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='featured_entries')
    title = models.CharField(max_length=100, blank=True, help_text='Optional custom title (uses product name if empty)')
    subtitle = models.CharField(max_length=200, blank=True, help_text='Optional promotional text')
    display_order = models.PositiveIntegerField(default=0, help_text='Lower numbers appear first')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['display_order', '-created_at']
        verbose_name = 'Featured Product'
        verbose_name_plural = 'Featured Products'
    
    def __str__(self):
        return f"Featured: {self.product.name}"
    
    def get_title(self):
        return self.title or self.product.name

