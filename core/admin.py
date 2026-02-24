from django.contrib import admin
from .models import Actualite, Animateur, Parrain, StationSettings
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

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


@admin.register(Actualite)
class ActualiteAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'titre_court', 'emission_link', 'auteur', 'statut', 'video_badge', 'date_publication', 'actions_links')
    list_filter = ('statut', 'date_publication', 'emission', 'auteur')
    search_fields = ('titre', 'contenu', 'slug','auteur__username', 'auteur__first_name', 'auteur__last_name')
    prepopulated_fields = {'slug': ('titre',)}
    readonly_fields = ('image_large_preview', 'date_publication', 'view_on_site_link','video_youtube_id', 'preview_video')
    list_editable = ('statut',)
    raw_id_fields = ('auteur',)
    
    date_hierarchy = 'date_publication'
    
    fieldsets = (
        ('Contenu principal', {
            'fields': ('titre', 'slug', 'contenu')
        }),
        ('Image', {
            'fields': ('image', 'image_large_preview'),
            'classes': ('collapse',)
        }),
        ('Vidéo', {
            'fields': ('video_url', 'video_fichier'),
            'description': 'Ajoutez soit un lien YouTube, soit une vidéo locale (pas les deux).',
        }),
        ('Relations', {
            'fields': ('auteur', 'emission')
        }),
        ('Publication', {
            'fields': ('statut', 'date_publication')
        }),
        ('Métadonnées', {
            'fields': ('view_on_site_link',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['publish_actualites', 'unpublish_actualites']
    
    def titre_court(self, obj):
        """Truncate title for list display"""
        if len(obj.titre) > 60:
            return f"{obj.titre[:60]}..."
        return obj.titre
    titre_court.short_description = "Titre"
    titre_court.admin_order_field = 'titre'
    
    def image_preview(self, obj):
        """Small image preview in list"""
        if obj.image:
            return format_html(
                '<img src="{}" width="80" height="50" style="object-fit: cover; border-radius: 5px;" />',
                obj.image.url
            )
        return format_html(
            '<div style="width: 80px; height: 50px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 5px; display: flex; align-items: center; justify-content: center; color: white;">'
            '<i class="bi bi-newspaper"></i></div>'
        )
    image_preview.short_description = "Image"
    
    def image_large_preview(self, obj):
        """Large image preview in detail"""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 500px; max-height: 300px; object-fit: contain; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                obj.image.url
            )
        return "Aucune image"
    image_large_preview.short_description = "Aperçu de l'image"
    
    def statut_badge(self, obj):
        """Display status with colored badge"""
        if obj.statut == 'publie':
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 0.85em;">'
                '<i class="bi bi-check-circle"></i> Publié</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #6c757d; color: white; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 0.85em;">'
                '<i class="bi bi-clock"></i> Brouillon</span>'
            )
    statut_badge.short_description = "Statut"
    statut_badge.admin_order_field = 'statut'
    
    def emission_link(self, obj):
        """Link to related show"""
        if obj.emission:
            url = reverse('admin:shows_show_change', args=[obj.emission.pk])
            return format_html('<a href="{}">{}</a>', url, obj.emission.title)
        return "-"
    emission_link.short_description = "Émission"
    
    def view_on_site_link(self, obj):
        """Link to view on site"""
        if obj.pk and obj.statut == 'publie':
            url = obj.get_absolute_url()
            return format_html(
                '<a href="{}" target="_blank" class="button">Voir sur le site <i class="bi bi-box-arrow-up-right"></i></a>',
                url
            )
        return "Enregistrez d'abord pour voir sur le site"
    view_on_site_link.short_description = "Lien public"
    
    def actions_links(self, obj):
        """Quick action links"""
        if obj.pk:
            if obj.statut == 'brouillon':
                return format_html(
                    '<a href="#" onclick="return false;" style="color: #28a745;" title="Publier">'
                    '<i class="bi bi-eye"></i></a>'
                )
            else:
                return format_html(
                    '<a href="#" onclick="return false;" style="color: #ffc107;" title="Dépublier">'
                    '<i class="bi bi-eye-slash"></i></a>'
                )
        return "-"
    actions_links.short_description = "Actions"
    
    def publish_actualites(self, request, queryset):
        """Bulk publish action"""
        count = queryset.update(statut='publie')
        self.message_user(request, f"{count} actualité(s) publiée(s) avec succès.")
    publish_actualites.short_description = "Publier les actualités sélectionnées"
    
    def unpublish_actualites(self, request, queryset):
        """Bulk unpublish action"""
        count = queryset.update(statut='brouillon')
        self.message_user(request, f"{count} actualité(s) mise(s) en brouillon.")
    unpublish_actualites.short_description = "Mettre en brouillon les actualités sélectionnées"
    
    def save_model(self, request, obj, form, change):
        """Auto-set author on creation"""
        if not change:  # If creating new
            obj.auteur = request.user
        super().save_model(request, obj, form, change)
    
    
    

    def video_badge(self, obj):
        if obj.has_youtube:
            return format_html('<span style="color:#FF0000">▶ YouTube</span>')
        if obj.video_fichier:
            return format_html('<span style="color:#0d6efd">📁 Local</span>')
        return '—'
    video_badge.short_description = 'Vidéo'

    def preview_video(self, obj):
        if obj.has_youtube:
            return format_html(
                '<iframe width="400" height="225" src="{}" frameborder="0" allowfullscreen></iframe>',
                obj.youtube_embed_url
            )
        return '—'
    preview_video.short_description = 'Aperçu vidéo'
    class Media:
        css = {
            'all': ('https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css',)
        }
        
        




