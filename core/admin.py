from django.contrib import admin
from .models import StationSettings


@admin.register(StationSettings)
class StationSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'frequency', 'slogan', 'description', 'logo', 'start_year')
        }),
        ('Couleurs de la marque', {
            'fields': ('primary_color', 'secondary_color', 'accent_color'),
            'classes': ('collapse',)
        }),
        ('Streaming', {
            'fields': ('icecast_stream_url',)
        }),
        ('Réseaux sociaux', {
            'fields': ('facebook_url', 'twitter_url', 'instagram_url', 'youtube_url', 'tiktok_url'),
            'classes': ('collapse',)
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'address'),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )
    
    list_display = ('name', 'frequency', 'start_year', 'updated_at')
    
    def has_add_permission(self, request):
        """Prevent adding more than one StationSettings"""
        return not StationSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of StationSettings"""
        return False