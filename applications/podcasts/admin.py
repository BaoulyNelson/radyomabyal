from django.contrib import admin
from django.utils.html import format_html
from .models import EpisodePodcast, EtiquettePodcast, ProgressionPodcast


@admin.register(EtiquettePodcast)
class EtiquettePodcastAdmin(admin.ModelAdmin):
    list_display = ("nom", "identifiant", "compte_episodes")
    search_fields = ("nom",)
    prepopulated_fields = {"identifiant": ("nom",)}

    def compte_episodes(self, obj):
        count = obj.episodepodcast_set.count()
        return f"{count} épisode(s)"

    compte_episodes.short_description = "Épisodes"


@admin.register(EpisodePodcast)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = (
        "titre",
        "emission",
        "publie_le",
        "duration_display",
        "size_display",
        "featured_badge",
        "published_badge",
    )
    list_filter = ("est_publie", "mise_en_avant", "emission", "publie_le", "etiquettes")
    search_fields = ("titre", "description", "emission__titre")
    prepopulated_fields = {"identifiant": ("titre",)}
    filter_horizontal = ("etiquettes",)
    date_hierarchy = "publie_le"

    fieldsets = (
        (
            "Informations de base",
            {
                "fields": (
                    "emission",
                    "titre",
                    "identifiant",
                    "description",
                    "image_couverture",
                )
            },
        ),
        (
            "Audio",
            {
                "fields": ("fichier_audio", "url_audio", "duration", "file_size"),
                "description": "Fournir soit un fichier audio, soit une URL externe",
            },
        ),
        (
            "Métadonnées",
            {"fields": ("publie_le", "est_publie", "mise_en_avant", "etiquettes")},
        ),
        ("SEO", {"fields": ("description_meta",), "classes": ("collapse",)}),
    )

    readonly_fields = ("file_size",)

    def duration_display(self, obj):
        duration = obj.get_duration_display()
        if duration:
            return format_html(
                '<span style="font-family: monospace;">{}</span>', duration
            )
        return "-"

    duration_display.short_description = "Durée"

    def size_display(self, obj):
        size = obj.get_file_size_display()
        if size:
            return format_html(
                '<span style="color: #6c757d; font-size: 11px;">{}</span>', size
            )
        return "-"

    size_display.short_description = "Taille"

    def featured_badge(self, obj):
        if obj.is_featured:
            return format_html(
                '<span style="background: #ffc107; color: #000; padding: 2px 8px; '
                'border-radius: 3px; font-size: 11px; font-weight: bold;">★ FEATURED</span>'
            )
        return "-"

    featured_badge.short_description = "Mise en avant"

    def published_badge(self, obj):
        if obj.is_published:
            return format_html('<span style="color: #28a745;">● Publié</span>')
        return format_html('<span style="color: #dc3545;">○ Brouillon</span>')

    published_badge.short_description = "Statut"

    actions = [
        "publish_episodes",
        "unpublish_episodes",
        "feature_episodes",
        "unfeature_episodes",
    ]

    def publish_episodes(self, request, qs):
        qs.update(is_published=True)
        self.message_user(request, f"{qs.count()} épisode(s) publié(s).")

    publish_episodes.short_description = "✅ Publier les épisodes sélectionnés"

    def unpublish_episodes(self, request, qs):
        qs.update(is_published=False)
        self.message_user(request, f"{qs.count()} épisode(s) dépublié(s).")

    unpublish_episodes.short_description = "📋 Dépublier les épisodes sélectionnés"

    def feature_episodes(self, request, qs):
        qs.update(is_featured=True)
        self.message_user(request, f"{qs.count()} épisode(s) mis en avant.")

    feature_episodes.short_description = "⭐ Mettre en avant"

    def unfeature_episodes(self, request, qs):
        qs.update(is_featured=False)
        self.message_user(
            request, f"{qs.count()} épisode(s) retirés de la mise en avant."
        )

    unfeature_episodes.short_description = "➖ Retirer de la mise en avant"

    def save_model(self, request, obj, form, change):
        """Auto-calculate file size when saving"""
        if obj.audio_file and not obj.file_size:
            try:
                obj.file_size = obj.audio_file.size
            except:
                pass
        super().save_model(request, obj, form, change)


@admin.register(ProgressionPodcast)
class ProgressionPodcastAdmin(admin.ModelAdmin):
    list_display = (
        "utilisateur",
        "episode",
        "favori",
        "position_secondes",
        "modifie_le",
    )
    list_filter = ("favori", "modifie_le")
    search_fields = ("utilisateur__username", "utilisateur__email", "episode__titre")
    readonly_fields = ("modifie_le",)
