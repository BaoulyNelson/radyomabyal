from .models import DashboardLog


def log_dashboard_action(user, action, model_name='', object_id=None, details=''):
    """
    Log an action performed in the dashboard.
    
    Args:
        user: User object
        action: Description of the action (e.g., "Création d'émission", "Modification de settings")
        model_name: Name of the model affected
        object_id: ID of the object affected
        details: Additional details about the action
    """
    try:
        DashboardLog.objects.create(
            user=user,
            action=action,
            model_name=model_name,
            object_id=object_id,
            details=details
        )
    except Exception as e:
        # Fail silently to not interrupt the main action
        print(f"Error logging dashboard action: {e}")


def get_dashboard_stats():
    """
    Get statistics for dashboard display.
    
    Returns:
        dict: Dictionary containing various statistics
    """
    from shows.models import Show
    from podcasts.models import Episode
    from contact.models import ContactMessage
    
    return {
        'shows_count': Show.objects.filter(is_active=True).count(),
        'episodes_count': Episode.objects.filter(is_published=True).count(),
        'unread_messages': ContactMessage.objects.filter(is_read=False).count(),
        'recent_episodes': Episode.objects.filter(is_published=True).order_by('-published_date')[:5],
    }