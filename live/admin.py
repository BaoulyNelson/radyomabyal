from django.contrib import admin
from django.utils.html import format_html
from .models import OnAirStatus


@admin.register(OnAirStatus)
class OnAirStatusAdmin(admin.ModelAdmin):
    list_display = ('status_badge', 'display_message', 'updated_at')
    fields = ('is_live', 'current_show', 'custom_message')
    
    def status_badge(self, obj):
        if obj.is_live:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 10px; '
                'border-radius: 3px; font-weight: bold;">● EN DIRECT</span>'
            )
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 3px 10px; '
            'border-radius: 3px;">○ Hors antenne</span>'
        )
    status_badge.short_description = 'Statut'
    
    def display_message(self, obj):
        return obj.get_display_message()
    display_message.short_description = 'Message affiché'
    
    def has_add_permission(self, request):
        """Prevent adding more than one OnAirStatus"""
        return not OnAirStatus.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of OnAirStatus"""
        return False