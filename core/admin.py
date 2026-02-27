from django.contrib import admin
from .models import Animateur, Parrain, StationSettings
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
@admin.register(StationSettings)
class StationSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('🎙️ Identité', {
            'fields': ('name', 'frequency', 'slogan', 'tagline',
                       'description', 'logo', 'logo_url', 'start_year')
        }),
        ('📢 Fil d\'alerte', {
            'fields': ('breaking_ticker',)
        }),
        ('🎨 Couleurs', {
            'fields': ('primary_color', 'secondary_color', 'accent_color'),
            'classes': ('collapse',)
        }),
        ('📡 Streaming', {
            'fields': ('icecast_stream_url',)
        }),
        ('📱 Réseaux sociaux', {
            'fields': ('facebook_url', 'twitter_url', 'instagram_url',
                       'youtube_url', 'tiktok_url'),
        }),
        ('📞 Contact', {
            'fields': ('email', 'phone', 'address'),
            'classes': ('collapse',)
        }),
        ('📄 Pied de page', {
            'fields': ('footer_text',)
        }),
        ('🔍 SEO', {
            'fields': ('meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )

    list_display = ('name', 'frequency', 'start_year', 'updated_at')

    def has_add_permission(self, request):
        return not StationSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
    
    
 



@admin.register(Animateur)
class AnimateurAdmin(admin.ModelAdmin):
    list_display = ('avatar_preview', 'nom_complet', 'role', 'email','is_featured', 'social_links', 'date_creation')
    list_filter = ('role','is_featured')
    search_fields = ('prenom', 'nom', 'email', 'role', 'bio')
    readonly_fields = ('avatar_large_preview', 'date_creation')
    actions = ['marquer_featured', 'retirer_featured']
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('prenom', 'nom', 'email', 'role', 'is_featured')
        }),
        ('Photo', {
            'fields': ('logo', 'avatar_large_preview')
        }),
        ('Biographie', {
            'fields': ('bio',)
        }),
        ('Réseaux sociaux', {
            'fields': ('facebook', 'twitter', 'instagram'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('date_creation',),
            'classes': ('collapse',)
        }),
    )
    
    def nom_complet(self, obj):
        """Display full name"""
        return f"{obj.prenom} {obj.nom}"
    nom_complet.short_description = "Nom complet"
    
    def marquer_featured(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f"{queryset.count()} animateur(s) mis en avant.")
    marquer_featured.short_description = "Mettre en avant les animateurs sélectionnés"

    def retirer_featured(self, request, queryset):
        queryset.update(is_featured=False)
        self.message_user(request, f"{queryset.count()} animateur(s) retirés de la mise en avant.")
    retirer_featured.short_description = "Retirer de la mise en avant"
    
    def avatar_preview(self, obj):
        """Small avatar preview in list"""
        if obj.logo:
            return format_html(
                '<img src="{}" width="40" height="40" style="border-radius: 50%; object-fit: cover;" />',
                obj.logo.url
            )
        return format_html(
            '<div style="width: 40px; height: 40px; border-radius: 50%; background: #ddd; display: flex; align-items: center; justify-content: center;">'
            '<i class="bi bi-person"></i></div>'
        )
    avatar_preview.short_description = "Photo"
    
    def avatar_large_preview(self, obj):
        """Large avatar preview in detail"""
        if obj.logo:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; border-radius: 10px;" />',
                obj.logo.url
            )
        return "Aucune photo"
    avatar_large_preview.short_description = "Aperçu de la photo"
    
    def social_links(self, obj):
        """Display social media icons"""
        links = []
        if obj.facebook:
            links.append('<a href="{}" target="_blank" title="Facebook"><i class="bi bi-facebook"></i></a>'.format(obj.facebook))
        if obj.twitter:
            links.append('<a href="{}" target="_blank" title="Twitter"><i class="bi bi-twitter-x"></i></a>'.format(obj.twitter))
        if obj.instagram:
            links.append('<a href="{}" target="_blank" title="Instagram"><i class="bi bi-instagram"></i></a>'.format(obj.instagram))
        
        if links:
            return format_html(' '.join(links))
        return "-"
    social_links.short_description = "Réseaux"
    
    def date_creation(self, obj):
        """Format creation date"""
        if hasattr(obj, 'created_at'):
            return obj.created_at.strftime('%d/%m/%Y %H:%M')
        return "-"
    date_creation.short_description = "Créé le"
    
    class Media:
        css = {
            'all': ('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css',)
        }


@admin.register(Parrain)
class ParrainAdmin(admin.ModelAdmin):
    list_display = ('logo_preview', 'nom', 'type_parrainage', 'contact', 'date_creation')
    list_filter = ('type_parrainage', 'date_creation')
    search_fields = ('nom', 'contact', 'details')
    readonly_fields = ('logo_large_preview', 'date_creation')
    list_editable = ('type_parrainage',)
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('nom', 'contact', 'type_parrainage')
        }),
        ('Logo', {
            'fields': ('logo', 'logo_large_preview')
        }),
        ('Détails', {
            'fields': ('details',)
        }),
        ('Métadonnées', {
            'fields': ('date_creation',),
            'classes': ('collapse',)
        }),
    )
    
    ordering = ('-type_parrainage', '-date_creation')
    
    def logo_preview(self, obj):
        """Small logo preview in list"""
        if obj.logo:
            return format_html(
                '<img src="{}" width="60" height="40" style="object-fit: contain;" />',
                obj.logo.url
            )
        return format_html(
            '<div style="width: 60px; height: 40px; background: #f0f0f0; display: flex; align-items: center; justify-content: center; border-radius: 5px;">'
            '<i class="bi bi-building"></i></div>'
        )
    logo_preview.short_description = "Logo"
    
    def logo_large_preview(self, obj):
        """Large logo preview in detail"""
        if obj.logo:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 200px; object-fit: contain; border: 1px solid #ddd; padding: 10px; border-radius: 5px;" />',
                obj.logo.url
            )
        return "Aucun logo"
    logo_large_preview.short_description = "Aperçu du logo"
    
    def type_badge(self, obj):
        """Display type with colored badge"""
        colors = {
            'or': '#FFD700',
            'argent': '#C0C0C0',
            'bronze': '#CD7F32',
        }
        color = colors.get(obj.type_parrainage, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: {}; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 0.85em;">{}</span>',
            color,
            '#000' if obj.type_parrainage != 'bronze' else '#fff',
            obj.get_type_parrainage_display()
        )
    type_badge.short_description = "Type de parrainage"
    type_badge.admin_order_field = 'type_parrainage'
    
    class Media:
        css = {
            'all': ('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css',)
        }





