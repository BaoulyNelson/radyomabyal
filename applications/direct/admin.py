from django.contrib import admin
from django.utils.html import format_html
from .models import MessageAuditeur, StatutAntenne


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


@admin.action(description="Approuver les messages sélectionnés")
def approuver_messages(modeladmin, request, queryset):
    queryset.update(statut=MessageAuditeur.APPROUVE)
    modeladmin.message_user(request, f"{queryset.count()} message(s) approuvé(s).")


@admin.action(description="Refuser les messages sélectionnés")
def refuser_messages(modeladmin, request, queryset):
    queryset.update(statut=MessageAuditeur.REFUSE)
    modeladmin.message_user(request, f"{queryset.count()} message(s) refusé(s).")


@admin.register(MessageAuditeur)
class MessageAuditeurAdmin(admin.ModelAdmin):
    list_display = ("nom", "emission", "statut", "avec_audio", "cree_le")
    list_filter = ("statut", "cree_le", "emission")
    search_fields = ("nom", "courriel", "message")
    readonly_fields = ("utilisateur", "cree_le", "modifie_le", "apercu_audio")
    actions = (approuver_messages, refuser_messages)

    fieldsets = (
        ("Auditeur", {"fields": ("nom", "courriel", "utilisateur", "emission")}),
        ("Contenu", {"fields": ("message", "fichier_audio", "apercu_audio")}),
        ("Modération", {"fields": ("statut", "cree_le", "modifie_le")}),
    )

    @admin.display(description="Écouter l’audio")
    def apercu_audio(self, obj):
        if not obj or not obj.fichier_audio:
            return "Aucun audio joint."
        return format_html(
            '<audio controls preload="none" src="{}">'
            "Votre navigateur ne prend pas en charge la lecture audio."
            "</audio>",
            obj.fichier_audio.url,
        )

    @admin.display(boolean=True, description="Audio")
    def avec_audio(self, obj):
        return bool(obj.fichier_audio)
