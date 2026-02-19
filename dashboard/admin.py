from django.contrib import admin
from django.utils.html import format_html
from .models import UserProfile, DashboardLog


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role_badge', 'phone', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone')
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations de profil', {
            'fields': ('role', 'phone', 'avatar')
        }),
    )
    
    def role_badge(self, obj):
        if obj.role == 'station_manager':
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 10px; '
                'border-radius: 3px; font-size: 11px; font-weight: bold;">MANAGER</span>'
            )
        return format_html(
            '<span style="background: #17a2b8; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-size: 11px;">ÉDITEUR</span>'
        )
    role_badge.short_description = 'Rôle'


@admin.register(DashboardLog)
class DashboardLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'model_name', 'object_id', 'timestamp')
    list_filter = ('model_name', 'timestamp')
    search_fields = ('user__username', 'action', 'details')
    readonly_fields = ('user', 'action', 'model_name', 'object_id', 'details', 'timestamp')
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        """Logs are created automatically"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Logs cannot be modified"""
        return False