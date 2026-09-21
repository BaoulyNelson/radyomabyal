from django.contrib import admin
from django.utils.html import format_html
from .models import StatutAntenne


@admin.register(StatutAntenne)
class StatutAntenneAdmin(admin.ModelAdmin):
    list_display = ("badge_statut", "message_affiche", "modifie_le")
    fields = (
        "est_en_direct",
        "emission_actuelle",
        "message_personnalise",
        "mode_automatique",
    )

    def badge_statut(self, obj):
        if obj.est_en_direct:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 10px; '
                'border-radius: 3px; font-weight: bold;">● EN DIRECT</span>'
            )
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 3px 10px; '
            'border-radius: 3px;">○ Hors antenne</span>'
        )

    badge_statut.short_description = "Statut"

    def message_affiche(self, obj):
        return obj.obtenir_message_affiche()

    message_affiche.short_description = "Message affiché"

    def has_add_permission(self, request):
        """Empêcher plusieurs statuts d’antenne."""
        return not StatutAntenne.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """Empêcher la suppression du statut d’antenne."""
        return False
