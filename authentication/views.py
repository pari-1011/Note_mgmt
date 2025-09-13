from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm


class CustomLoginView(LoginView):
    """Custom login view with role-based redirects"""
    form_class = CustomAuthenticationForm
    template_name = 'authentication/login.html'
    
    def get_success_url(self):
        user = self.request.user
        if user.is_admin_user():
            return reverse_lazy('dashboard:admin_dashboard')
        elif user.is_teacher():
            return reverse_lazy('dashboard:teacher_dashboard')
        else:
            return reverse_lazy('dashboard:student_dashboard')
    
    def form_invalid(self, form):
        messages.error(self.request, 'Invalid username or password.')
        return super().form_invalid(form)


class SignUpView(CreateView):
    """User registration view"""
    form_class = CustomUserCreationForm
    template_name = 'authentication/signup.html'
    success_url = reverse_lazy('authentication:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.save()
        
        if user.role == 'teacher':
            messages.info(
                self.request,
                'Your account has been created! Please wait for admin approval to access teacher features.'
            )
        else:
            messages.success(
                self.request,
                'Your account has been created successfully! You can now log in.'
            )
            
        return response
    
    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return super().form_invalid(form)


@login_required
def profile_view(request):
    """User profile view"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('authentication:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'authentication/profile.html', {'form': form})


def home_view(request):
    """Home page view - redirects to appropriate dashboard if authenticated"""
    if request.user.is_authenticated:
        if request.user.is_admin_user():
            return redirect('dashboard:admin_dashboard')
        elif request.user.is_teacher():
            return redirect('dashboard:teacher_dashboard')
        else:
            return redirect('dashboard:student_dashboard')
    
    return render(request, 'authentication/home.html')
