from django.contrib import admin
from django.utils.html import format_html
from .models import CreneauHoraire, Emission, RappelEmission


class CreneauHoraireInline(admin.TabularInline):
    model = CreneauHoraire
    extra = 1
    fields = ("jour_semaine", "heure_debut", "heure_fin", "recurrent", "actif")


@admin.register(Emission)
class EmissionAdmin(admin.ModelAdmin):
    list_display = (
        "titre",
        "afficher_animateurs",
        "badge_mise_en_avant",
        "badge_actif",
        "ordre",
        "modifie_le",
    )
    list_filter = ("mise_en_avant", "actif", "cree_le")
    search_fields = ("titre", "animateurs__prenom", "animateurs__nom", "description")
    prepopulated_fields = {"identifiant": ("titre",)}
    list_editable = ("ordre",)
    filter_horizontal = ("animateurs",)
    inlines = [CreneauHoraireInline]

    def afficher_animateurs(self, obj):
        return ", ".join([str(a) for a in obj.animateurs.all()])

    afficher_animateurs.short_description = "Animateur(s)"

    fieldsets = (
        (
            "Informations de base",
            {
                "fields": (
                    "titre",
                    "identifiant",
                    "animateurs",
                    "description",
                    "image_couverture",
                    "url_image_couverture",
                )
            },
        ),
        ("Options", {"fields": ("mise_en_avant", "actif", "ordre")}),
    )

    def badge_mise_en_avant(self, obj):
        if obj.mise_en_avant:
            return format_html(
                '<span style="background: #ffc107; color: #000; padding: 2px 8px; '
                'border-radius: 3px; font-size: 11px; font-weight: bold;">★ À LA UNE</span>'
            )
        return "-"

    badge_mise_en_avant.short_description = "Mise en avant"

    def badge_actif(self, obj):
        if obj.actif:
            return format_html('<span style="color: #28a745;">● Actif</span>')
        return format_html('<span style="color: #dc3545;">○ Inactif</span>')

    badge_actif.short_description = "Statut"


@admin.register(CreneauHoraire)
class CreneauHoraireAdmin(admin.ModelAdmin):
    list_display = (
        "emission",
        "nom_jour",
        "plage_horaire",
        "badge_recurrent",
        "badge_actif",
    )
    list_filter = ("jour_semaine", "recurrent", "actif", "emission")
    search_fields = ("emission__titre",)

    fieldsets = (
        ("Émission", {"fields": ("emission",)}),
        ("Horaires", {"fields": ("jour_semaine", "heure_debut", "heure_fin")}),
        ("Options", {"fields": ("recurrent", "actif", "notes")}),
    )

    def nom_jour(self, obj):
        return obj.get_jour_semaine_display()

    nom_jour.short_description = "Jour"
    nom_jour.admin_order_field = "jour_semaine"

    def plage_horaire(self, obj):
        return (
            f"{obj.heure_debut.strftime('%H:%M')} - {obj.heure_fin.strftime('%H:%M')}"
        )

    plage_horaire.short_description = "Horaire"

    def badge_recurrent(self, obj):
        if obj.recurrent:
            return format_html('<span style="color: #17a2b8;">⟲ Récurrent</span>')
        return "-"

    badge_recurrent.short_description = "Type"

    def badge_actif(self, obj):
        if obj.actif:
            return format_html('<span style="color: #28a745;">● Actif</span>')
        return format_html('<span style="color: #dc3545;">○ Inactif</span>')

    badge_actif.short_description = "Statut"


@admin.register(RappelEmission)
class RappelEmissionAdmin(admin.ModelAdmin):
    list_display = (
        "utilisateur",
        "emission",
        "actif",
        "cree_le",
        "derniere_occurrence_envoyee",
    )
    list_filter = ("actif", "emission")
    search_fields = ("utilisateur__username", "utilisateur__email", "emission__titre")
    readonly_fields = ("cree_le", "derniere_occurrence_envoyee")
