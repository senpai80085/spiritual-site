from django.shortcuts import render, redirect
from django.contrib.auth import login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class RegistrationForm(UserCreationForm):
    """Enhanced registration form with email field"""
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    # Get user's recent orders
    orders = request.user.orders.all().order_by('-created_at')[:5]
    return render(request, 'registration/profile.html', {
        'user': request.user,
        'orders': orders
    })

def logout_view(request):
    """Custom logout that shows confirmation on GET and logs out on POST"""
    if request.method == 'POST':
        auth_logout(request)
        return redirect('home')
    return render(request, 'registration/logout.html')
