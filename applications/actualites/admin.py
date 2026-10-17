from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Article, ImageArticle, Categorie, Etiquette, Commentaire, Infolettre
from django.contrib.auth import get_user_model


class ImageArticleInline(admin.TabularInline):
    model = ImageArticle
    extra = 2
    fields = ("image", "url_externe", "legende", "ordre")
    ordering = ("ordre",)


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nom_colore", "identifiant", "icone", "ordre")
    list_editable = ("ordre",)
    prepopulated_fields = {"identifiant": ("nom",)}
    search_fields = ("nom",)

    def nom_colore(self, obj):
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;border-radius:4px">{}</span>',
            obj.couleur,
            obj.nom,
        )

    nom_colore.short_description = "Catégorie"


@admin.register(Etiquette)
class EtiquetteAdmin(admin.ModelAdmin):
    list_display = ("nom", "identifiant")
    prepopulated_fields = {"identifiant": ("nom",)}
    search_fields = ("nom",)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "titre_colonne",
        "badge_categorie",
        "auteur",
        "badge_statut",
        "actualite_urgente",
        "vues",
        "temps_lecture",
        "publie_le",
    )
    list_filter = ("statut", "actualite_urgente", "categorie", "publie_le")
    search_fields = ("titre", "extrait", "contenu")
    prepopulated_fields = {"identifiant": ("titre",)}
    # autocomplete_fields = ('author',)
    filter_horizontal = ("etiquettes",)
    date_hierarchy = "publie_le"
    inlines = [ImageArticleInline]
    save_on_top = True
    list_per_page = 25
    actions = [
        "publier_articles",
        "mettre_a_la_une",
        "remettre_en_brouillon",
        "marquer_urgentes",
        "retirer_urgentes",
    ]

    fieldsets = (
        (
            "📝 Contenu principal",
            {
                "fields": (
                    "titre",
                    "identifiant",
                    "sous_titre",
                    "auteur",
                    "categorie",
                    "etiquettes",
                    "extrait",
                    "contenu",
                )
            },
        ),
        (
            "🖼️ Image de couverture",
            {
                "fields": ("image_couverture", "url_image_couverture"),
                "description": "Si l'URL externe est renseignée, elle prend la priorité sur l'image uploadée.",
            },
        ),
        (
            "🎬 Vidéo",
            {
                "fields": ("type_video", "url_video", "fichier_video"),
                "description": "Choisissez le type de vidéo puis renseignez le champ correspondant.",
            },
        ),
        ("📊 Publication", {"fields": ("statut", "actualite_urgente")}),
        (
            "🔍 SEO",
            {"fields": ("titre_meta", "description_meta"), "classes": ("collapse",)},
        ),
    )

    def save_model(self, request, obj, form, change):
        # Génération automatique du résumé si vide
        super().save_model(request, obj, form, change)

    def titre_colonne(self, obj):
        return format_html("<strong>{}</strong>", obj.titre[:60])

    titre_colonne.short_description = "Titre"

    def badge_categorie(self, obj):
        if obj.categorie:
            return format_html(
                '<span style="background:{};color:#fff;padding:1px 8px;border-radius:4px;font-size:11px">{}</span>',
                obj.categorie.couleur,
                obj.categorie.nom,
            )
        return "—"

    badge_categorie.short_description = "Catégorie"

    def badge_statut(self, obj):
        colors = {"brouillon": "#6c757d", "publie": "#198754", "a_la_une": "#E63946"}
        labels = {"brouillon": "Brouillon", "publie": "Publié", "a_la_une": "À la une"}
        return format_html(
            '<span style="background:{};color:#fff;padding:1px 8px;border-radius:4px;font-size:11px">{}</span>',
            colors.get(obj.statut, "#ccc"),
            labels.get(obj.statut, obj.statut),
        )

    badge_statut.short_description = "Statut"

    def publier_articles(self, request, qs):
        qs.update(statut="publie", publie_le=timezone.now())
        self.message_user(request, f"{qs.count()} article(s) publié(s).")

    publier_articles.short_description = "✅ Publier les articles sélectionnés"

    def mettre_a_la_une(self, request, qs):
        qs.update(statut="a_la_une", publie_le=timezone.now())
        self.message_user(request, f"{qs.count()} article(s) mis à la une.")

    mettre_a_la_une.short_description = "⭐ Mettre à la une"

    def remettre_en_brouillon(self, request, qs):
        qs.update(statut="brouillon")
        self.message_user(request, f"{qs.count()} article(s) repassé(s) en brouillon.")

    remettre_en_brouillon.short_description = "📋 Repasser en brouillon"

    def marquer_urgentes(self, request, qs):
        qs.update(actualite_urgente=True)
        self.message_user(
            request, f"{qs.count()} article(s) marqué(s) comme actualité urgente."
        )

    marquer_urgentes.short_description = "🔴 Marquer comme actualité urgente"

    def retirer_urgentes(self, request, qs):
        qs.update(actualite_urgente=False)
        self.message_user(
            request, f"{qs.count()} article(s) retiré(s) des actualités urgentes."
        )

    retirer_urgentes.short_description = "⬜ Retirer des actualités urgentes"

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        User = get_user_model()
        if request.user.is_superuser:
            form.base_fields["auteur"].queryset = User.objects.all()
        elif hasattr(request.user, "profile") and request.user.profile.role in (
            "station_manager",
            "admin",
        ):
            # Voit tous les journalistes et éditeurs
            form.base_fields["auteur"].queryset = User.objects.filter(
                profile__role__in=(
                    "journalist",
                    "content_editor",
                    "station_manager",
                    "admin",
                )
            )
        else:
            # Journaliste/éditeur ne voit que lui-même
            form.base_fields["auteur"].queryset = User.objects.filter(
                pk=request.user.pk
            )
        return form


@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ("nom", "article", "approuve", "cree_le")
    list_filter = ("approuve",)
    list_editable = ("approuve",)
    search_fields = ("nom", "courriel", "contenu")
    actions = ["approuver_commentaires"]

    def approuver_commentaires(self, request, qs):
        qs.update(approuve=True)
        self.message_user(request, f"{qs.count()} commentaire(s) approuvé(s).")

    approuver_commentaires.short_description = "✅ Approuver"


@admin.register(Infolettre)
class InfolettreAdmin(admin.ModelAdmin):
    list_display = ("courriel", "actif", "cree_le")
    list_filter = ("actif",)
    search_fields = ("courriel",)
