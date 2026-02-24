from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse



def dashboard_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.warning(request, 'Veuillez vous connecter.')
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")

        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)

        if hasattr(request.user, 'profile') and request.user.profile.role in [
            'station_manager',
            'content_editor',
            'journaliste'  # ← manquait ici
        ]:
            return view_func(request, *args, **kwargs)

        messages.error(request, 'Accès non autorisé.')
        return redirect('core:home')

    return wrapper



def station_manager_required(view_func):
    """
    Decorator to restrict access to station managers only.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Veuillez vous connecter pour accéder au dashboard.')
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        
        # Allow superusers
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        
        # Check if user is station manager
        if hasattr(request.user, 'profile') and request.user.profile.is_station_manager:
            return view_func(request, *args, **kwargs)
        
        messages.error(request, 'Vous n\'avez pas les permissions nécessaires.')
        return redirect('dashboard:index')
    
    return wrapper

def content_editor_required(view_func):
    """station_manager + content_editor uniquement — journaliste bloqué"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if hasattr(request.user, 'profile') and request.user.profile.role in [
            'station_manager', 'content_editor'
        ]:
            return view_func(request, *args, **kwargs)
        messages.error(request, 'Accès non autorisé.')
        return redirect('dashboard:index')
    return wrapper



def journalist_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Veuillez vous connecter.')
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        
        if hasattr(request.user, 'profile') and request.user.profile.role == 'journaliste':
            return view_func(request, *args, **kwargs)
        
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:home')
    
    return wrapper


def actualites_access_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('dashboard:login')}?next={request.path}")
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if hasattr(request.user, 'profile') and request.user.profile.role in [
            'station_manager', 'content_editor', 'journaliste'
        ]:
            return view_func(request, *args, **kwargs)
        messages.error(request, 'Accès non autorisé.')
        return redirect('core:home')
    return wrapper