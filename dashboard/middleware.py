from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


class RestrictAdminMiddleware:
    """
    Middleware to restrict access to Django admin interface.
    Only superusers can access /admin/.
    Regular dashboard users are redirected to custom dashboard.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if trying to access admin
        if request.path.startswith('/admin/'):
            # Allow superusers
            if request.user.is_authenticated and request.user.is_superuser:
                response = self.get_response(request)
                return response
            
            # Redirect authenticated non-superusers to dashboard
            if request.user.is_authenticated:
                messages.warning(request, 'Utilisez votre dashboard personnalisé pour gérer la station.')
                return redirect('dashboard:index')
            
            # Redirect unauthenticated users to dashboard login
            messages.info(request, 'Veuillez vous connecter avec vos identifiants.')
            return redirect('registration:login')
        
        response = self.get_response(request)
        return response