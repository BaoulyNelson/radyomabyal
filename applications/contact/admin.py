from django.contrib import admin
from django.utils.html import format_html
from .models import MessageContact


@admin.register(MessageContact)
class MessageContactAdmin(admin.ModelAdmin):
    list_display = ("nom", "courriel", "affichage_sujet", "badge_lecture", "cree_le")
    list_filter = ("est_lu", "cree_le")
    search_fields = ("nom", "courriel", "sujet", "contenu")
    readonly_fields = ("nom", "courriel", "sujet", "contenu", "cree_le")
    date_hierarchy = "cree_le"

    fields = ("nom", "courriel", "sujet", "contenu", "est_lu", "cree_le")

    def affichage_sujet(self, obj):
        if obj.sujet:
            return obj.sujet
        return format_html('<em style="color: #999;">Pas de sujet</em>')

    affichage_sujet.short_description = "Sujet"

    def badge_lecture(self, obj):
        if obj.est_lu:
            return format_html('<span style="color: #6c757d;">✓ Lu</span>')
        return format_html(
            '<span style="background: #007bff; color: white; padding: 2px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">● NOUVEAU</span>'
        )

    badge_lecture.short_description = "Statut"

    def has_add_permission(self, request):
        """Empêcher la création manuelle de messages."""
        return False

    actions = ["marquer_comme_lus", "marquer_comme_non_lus"]

    def marquer_comme_lus(self, request, queryset):
        updated = queryset.update(est_lu=True)
        self.message_user(request, f"{updated} message(s) marqué(s) comme lu(s).")

    marquer_comme_lus.short_description = "Marquer comme lu"

    def marquer_comme_non_lus(self, request, queryset):
        updated = queryset.update(est_lu=False)
        self.message_user(request, f"{updated} message(s) marqué(s) comme non lu(s).")

    marquer_comme_non_lus.short_description = "Marquer comme non lu"
