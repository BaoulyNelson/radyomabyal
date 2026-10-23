from django.contrib import admin
from .models import Animateur, Parrain, StationSettings
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe


@admin.register(StationSettings)
class StationSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "🎙️ Identité",
            {
                "fields": (
                    "nom",
                    "frequence",
                    "slogan",
                    "accroche",
                    "description",
                    "logo",
                    "url_logo",
                    "annee_creation",
                )
            },
        ),
        ("📢 Fil d'alerte", {"fields": ("fil_alerte",)}),
        (
            "🎨 Couleurs",
            {
                "fields": ("couleur_primaire", "couleur_secondaire", "couleur_accent"),
                "classes": ("collapse",),
            },
        ),
        (
            "📡 Streaming",
            {
                "fields": ("url_flux_icecast", "url_video_direct"),
                "description": (
                    "Pour la vidéo, collez l’URL d’intégration fournie par votre "
                    "plateforme (par exemple YouTube Live). Le flux doit être "
                    "public et autoriser l’intégration sur votre site."
                ),
            },
        ),
        (
            "📱 Réseaux sociaux",
            {
                "fields": (
                    "url_facebook",
                    "url_twitter",
                    "url_instagram",
                    "url_youtube",
                    "url_tiktok",
                ),
            },
        ),
        (
            "📞 Contact",
            {"fields": ("courriel", "telephone", "adresse"), "classes": ("collapse",)},
        ),
        ("📄 Pied de page", {"fields": ("texte_pied_page",)}),
        (
            "🔍 SEO",
            {
                "fields": ("description_meta", "mots_cles_meta"),
                "classes": ("collapse",),
            },
        ),
        # ✅ Nouveau fieldset Google
        (
            "🌐 Google Search Console",
            {
                "fields": ("verification_google",),
                "description": "Collez uniquement le code (ex: f954842a7ede02af), sans guillemets ni balise HTML.",
            },
        ),
    )

    list_display = ("nom", "frequence", "annee_creation", "modifie_le")

    def has_add_permission(self, request):
        return not StationSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


from django.contrib import admin, messages
from django.utils.html import format_html
from .models import Don

# ─── Actions groupées ───────────────────────────────────────────


@admin.action(description="✅ Valider les dons sélectionnés")
def valider_dons(modeladmin, request, queryset):
    nb = queryset.filter(statut="en_attente").update(statut="valide")
    messages.success(request, f"{nb} don(s) validé(s) avec succès.")


@admin.action(description="❌ Rejeter les dons sélectionnés")
def rejeter_dons(modeladmin, request, queryset):
    nb = queryset.filter(statut="en_attente").update(statut="rejete")
    messages.warning(request, f"{nb} don(s) rejeté(s).")


@admin.action(description="🔄 Remettre en attente les dons sélectionnés")
def remettre_en_attente(modeladmin, request, queryset):
    nb = queryset.exclude(statut="en_attente").update(statut="en_attente")
    messages.info(request, f"{nb} don(s) remis en attente.")


# ─── Admin ──────────────────────────────────────────────────────


@admin.register(Don)
class DonAdmin(admin.ModelAdmin):
    list_display = (
        "nom_envoyeur",
        "montant",
        "methode",
        "statut_badge",
        "date_soumis",
        "apercu_preuve",
    )
    list_filter = ("statut", "methode", "date_soumis")
    search_fields = ("nom_envoyeur", "methode")
    actions = [valider_dons, rejeter_dons, remettre_en_attente]  # ← ici
    readonly_fields = (
        "nom_envoyeur",
        "montant",
        "methode",
        "date_soumis",
        "apercu_preuve_detail",
    )
    fields = (
        "nom_envoyeur",
        "montant",
        "methode",
        "date_soumis",
        "apercu_preuve_detail",
        "statut",
        "note_admin",
    )

    def statut_badge(self, obj):
        couleurs = {
            "en_attente": "#f0ad4e",
            "valide": "#5cb85c",
            "rejete": "#d9534f",
        }
        couleur = couleurs.get(obj.statut, "#999")
        return format_html(
            '<span style="background:{};color:#fff;padding:3px 10px;border-radius:4px;font-weight:bold;">{}</span>',
            couleur,
            obj.get_statut_display(),
        )

    statut_badge.short_description = "Statut"

    def apercu_preuve(self, obj):
        if obj.preuve:
            return format_html('<a href="{}" target="_blank">Voir</a>', obj.preuve.url)
        return "—"

    apercu_preuve.short_description = "Preuve"

    def apercu_preuve_detail(self, obj):
        if obj.preuve:
            return format_html(
                '<a href="{0}" target="_blank"><img src="{0}" style="max-width:400px;border-radius:6px;"/></a>',
                obj.preuve.url,
            )
        return "—"

    apercu_preuve_detail.short_description = "Preuve de dépôt"


@admin.register(Animateur)
class AnimateurAdmin(admin.ModelAdmin):
    list_display = (
        "avatar_preview",
        "nom_complet",
        "role",
        "email",
        "mise_en_avant",
        "social_links",
        "date_creation",
    )
    list_filter = ("role", "mise_en_avant")
    search_fields = ("prenom", "nom", "email", "role", "bio")
    readonly_fields = ("avatar_large_preview", "date_creation")
    actions = ["marquer_featured", "retirer_featured"]

    fieldsets = (
        (
            "Informations personnelles",
            {"fields": ("prenom", "nom", "email", "role", "mise_en_avant")},
        ),
        ("Photo", {"fields": ("logo", "url_photo", "avatar_large_preview")}),
        ("Biographie", {"fields": ("bio",)}),
        (
            "Réseaux sociaux",
            {"fields": ("facebook", "twitter", "instagram"), "classes": ("collapse",)},
        ),
        ("Métadonnées", {"fields": ("date_creation",), "classes": ("collapse",)}),
    )

    def nom_complet(self, obj):
        """Affiche le nom complet."""
        return f"{obj.prenom} {obj.nom}"

    nom_complet.short_description = "Nom complet"

    def marquer_featured(self, request, queryset):
        queryset.update(mise_en_avant=True)
        self.message_user(request, f"{queryset.count()} animateur(s) mis en avant.")

    marquer_featured.short_description = "Mettre en avant les animateurs sélectionnés"

    def retirer_featured(self, request, queryset):
        queryset.update(mise_en_avant=False)
        self.message_user(
            request, f"{queryset.count()} animateur(s) retirés de la mise en avant."
        )

    retirer_featured.short_description = "Retirer de la mise en avant"

    def avatar_preview(self, obj):
        """Affiche un petit aperçu de l'avatar dans la liste."""
        if obj.photo_src:
            return format_html(
                '<img src="{}" width="40" height="40" style="border-radius: 50%; object-fit: cover;" />',
                obj.photo_src,
            )
        return format_html(
            '<div style="width: 40px; height: 40px; border-radius: 50%; background: #ddd; display: flex; align-items: center; justify-content: center;">'
            '<i class="bi bi-person"></i></div>'
        )

    avatar_preview.short_description = "Photo"

    def avatar_large_preview(self, obj):
        """Affiche un grand aperçu de l'avatar dans le détail."""
        if obj.photo_src:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 200px; border-radius: 10px;" />',
                obj.photo_src,
            )
        return "Aucune photo"

    avatar_large_preview.short_description = "Aperçu de la photo"

    def social_links(self, obj):
        """Affiche les icônes des réseaux sociaux."""
        links = []
        if obj.facebook:
            links.append(
                '<a href="{}" target="_blank" title="Facebook"><i class="bi bi-facebook"></i></a>'.format(
                    obj.facebook
                )
            )
        if obj.twitter:
            links.append(
                '<a href="{}" target="_blank" title="Twitter"><i class="bi bi-twitter-x"></i></a>'.format(
                    obj.twitter
                )
            )
        if obj.instagram:
            links.append(
                '<a href="{}" target="_blank" title="Instagram"><i class="bi bi-instagram"></i></a>'.format(
                    obj.instagram
                )
            )

        if links:
            return format_html(" ".join(links))
        return "-"

    social_links.short_description = "Réseaux"

    def date_creation(self, obj):
        """Formate la date de création."""
        if hasattr(obj, "created_at"):
            return obj.created_at.strftime("%d/%m/%Y %H:%M")
        return "-"

    date_creation.short_description = "Créé le"

    class Media:
        css = {
            "all": (
                "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css",
            )
        }


@admin.register(Parrain)
class ParrainAdmin(admin.ModelAdmin):
    list_display = (
        "logo_preview",
        "nom",
        "type_parrainage",
        "contact",
        "date_creation",
    )
    list_filter = ("type_parrainage", "date_creation")
    search_fields = ("nom", "contact", "details")
    readonly_fields = ("logo_large_preview", "date_creation")
    list_editable = ("type_parrainage",)

    fieldsets = (
        ("Informations principales", {"fields": ("nom", "contact", "type_parrainage")}),
        ("Logo", {"fields": ("logo", "url_logo", "logo_large_preview")}),
        ("Détails", {"fields": ("details",)}),
        ("Métadonnées", {"fields": ("date_creation",), "classes": ("collapse",)}),
    )

    ordering = ("-type_parrainage", "-date_creation")

    def logo_preview(self, obj):
        """Affiche un petit aperçu du logo dans la liste."""
        if obj.logo_src:
            return format_html(
                '<img src="{}" width="60" height="40" style="object-fit: contain;" />',
                obj.logo_src,
            )
        return format_html(
            '<div style="width: 60px; height: 40px; background: #f0f0f0; display: flex; align-items: center; justify-content: center; border-radius: 5px;">'
            '<i class="bi bi-building"></i></div>'
        )

    logo_preview.short_description = "Logo"

    def logo_large_preview(self, obj):
        """Affiche un grand aperçu du logo dans le détail."""
        if obj.logo_src:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 200px; object-fit: contain; border: 1px solid #ddd; padding: 10px; border-radius: 5px;" />',
                obj.logo_src,
            )
        return "Aucun logo"

    logo_large_preview.short_description = "Aperçu du logo"

    def type_badge(self, obj):
        """Affiche le type avec un badge coloré."""
        colors = {
            "or": "#FFD700",
            "argent": "#C0C0C0",
            "bronze": "#CD7F32",
        }
        color = colors.get(obj.type_parrainage, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: {}; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 0.85em;">{}</span>',
            color,
            "#000" if obj.type_parrainage != "bronze" else "#fff",
            obj.get_type_parrainage_display(),
        )

    type_badge.short_description = "Type de parrainage"
    type_badge.admin_order_field = "type_parrainage"

    class Media:
        css = {
            "all": (
                "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css",
            )
        }
