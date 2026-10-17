from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
from ckeditor_uploader.fields import RichTextUploadingField
from django.utils.text import Truncator
import uuid
from django.utils.html import strip_tags
import html
from django.utils import timezone


class Categorie(models.Model):
    nom = models.CharField("Nom", max_length=100, unique=True)
    identifiant = models.SlugField(unique=True, blank=True)
    description = models.TextField("Description", blank=True)
    couleur = models.CharField(
        "Couleur (hex)", max_length=7, default="#E63946", help_text="Ex: #E63946"
    )
    icone = models.CharField(
        "Icône Bootstrap",
        max_length=50,
        default="bi-newspaper",
        help_text="Ex: bi-globe, bi-lightning",
    )
    ordre = models.PositiveIntegerField("Ordre", default=0)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ["ordre", "nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.identifiant:
            self.identifiant = slugify(self.nom)
        super().save(*args, **kwargs)

    def obtenir_url_absolue(self):
        return reverse("actualites:categorie", kwargs={"identifiant": self.identifiant})


class Etiquette(models.Model):
    nom = models.CharField("Étiquette", max_length=50, unique=True)
    identifiant = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Étiquette"
        verbose_name_plural = "Étiquettes"
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.identifiant:
            self.identifiant = slugify(self.nom)
        super().save(*args, **kwargs)


def chemin_couverture_article(instance, filename):
    ext = filename.rsplit(".", 1)[-1]
    return f"articles/covers/{uuid.uuid4().hex}.{ext}"


def chemin_video_article(instance, filename):
    ext = filename.rsplit(".", 1)[-1]
    return f"articles/videos/{uuid.uuid4().hex}.{ext}"


class Article(models.Model):
    CHOIX_STATUT = [
        ("brouillon", "Brouillon"),
        ("publie", "Publié"),
        ("a_la_une", "À la une"),
    ]
    CHOIX_TYPE_VIDEO = [
        ("aucune", "Aucune vidéo"),
        ("url", "Vidéo via URL (YouTube/Vimeo)"),
        ("televersement", "Vidéo téléversée"),
    ]

    titre = models.CharField("Titre", max_length=250)
    identifiant = models.SlugField(max_length=260, unique=True, blank=True)

    sous_titre = models.CharField("Sous-titre / Accroche", max_length=350, blank=True)
    auteur = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Auteur",
        related_name="articles",
    )
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Catégorie",
        related_name="articles",
    )
    etiquettes = models.ManyToManyField(
        Etiquette, blank=True, verbose_name="Étiquettes"
    )

    # ─── Image de couverture ──────────────────────────────────────────────────
    image_couverture = models.ImageField(
        "Image de couverture (upload)",
        upload_to=chemin_couverture_article,
        blank=True,
        null=True,
    )
    url_image_couverture = models.URLField(
        "Image de couverture (URL externe)",
        max_length=1000,
        blank=True,
        help_text="Si renseignée, elle remplace l'image uploadée.",
    )

    # ─── Contenu éditorial ────────────────────────────────────────────────────
    extrait = models.TextField("Résumé / Chapeau", max_length=500, blank=True)
    contenu = RichTextUploadingField("Contenu")

    # ─── Vidéo ────────────────────────────────────────────────────────────────
    type_video = models.CharField(
        "Type de vidéo", max_length=15, choices=CHOIX_TYPE_VIDEO, default="aucune"
    )
    url_video = models.URLField(
        "URL de la vidéo (YouTube / Vimeo)",
        blank=True,
        help_text="Collez l'URL publique (pas l'embed).",
    )
    fichier_video = models.FileField(
        "Fichier vidéo", upload_to=chemin_video_article, blank=True, null=True
    )

    # ─── Statut & dates ───────────────────────────────────────────────────────
    statut = models.CharField(
        "Statut", max_length=15, choices=CHOIX_STATUT, default="brouillon"
    )
    actualite_urgente = models.BooleanField("Actualité urgente", default=False)
    vues = models.PositiveIntegerField("Vues", default=0, editable=False)
    temps_lecture = models.PositiveSmallIntegerField(
        "Temps de lecture (min)", default=0, editable=False
    )
    publie_le = models.DateTimeField("Date de publication", blank=True, null=True)
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    # ─── SEO ──────────────────────────────────────────────────────────────────
    titre_meta = models.CharField("Titre méta", max_length=100, blank=True)
    description_meta = models.CharField("Description méta", max_length=300, blank=True)

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ["-publie_le", "-cree_le"]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.identifiant:
            base = slugify(self.titre)[:250]
            slug = base
            n = 1
            while Article.objects.filter(identifiant=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.identifiant = slug
        # Calcul automatique du temps de lecture
        import re

        words = len(re.findall(r"\w+", self.contenu or ""))
        self.temps_lecture = max(1, words // 200)

        # Résumé automatique si vide
        if not self.extrait and self.contenu:
            texte_propre = html.unescape(
                strip_tags(self.contenu)
            )  # supprime les balises + décode les entités HTML
            self.extrait = Truncator(texte_propre).chars(150)

        # 🔥 Gestion automatique de la date de publication
        if self.statut in ["publie", "a_la_une"] and not self.publie_le:
            self.publie_le = timezone.now()
        super().save(*args, **kwargs)  # ← ne jamais oublier cette ligne

    def obtenir_url_absolue(self):
        return reverse(
            "actualites:detail_article", kwargs={"identifiant": self.identifiant}
        )

    @property
    def couverture(self):
        """Retourne l'URL de l'image de couverture (externe en priorité)."""
        if self.url_image_couverture:
            return self.url_image_couverture
        if self.image_couverture:
            return self.image_couverture.url
        return None

    @property
    def url_video_integree(self):
        """Convertit l'URL publique YouTube/Vimeo en URL d'embed propre."""
        url = self.url_video.strip() if self.url_video else ""
        if not url:
            return None
        import re

        # YouTube
        yt = re.search(
            r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([A-Za-z0-9_\-]{11})",
            url,
        )
        if yt:
            return f"https://www.youtube-nocookie.com/embed/{yt.group(1)}?rel=0&modestbranding=1"
        # Vimeo
        vm = re.search(r"vimeo\.com/(\d+)", url)
        if vm:
            return f"https://player.vimeo.com/video/{vm.group(1)}?color=E63946"
        # URL déjà embed ou autre
        return url


def chemin_image_article(instance, filename):
    ext = filename.rsplit(".", 1)[-1]
    return f"articles/gallery/{uuid.uuid4().hex}.{ext}"


class ImageArticle(models.Model):
    """Galerie d'images supplémentaires liées à un article (comme Facebook)."""

    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="images_galerie"
    )
    image = models.ImageField(
        "Image", upload_to=chemin_image_article, blank=True, null=True
    )
    url_externe = models.URLField("URL externe", max_length=1000, blank=True)
    legende = models.CharField("Légende", max_length=250, blank=True)
    ordre = models.PositiveSmallIntegerField("Ordre", default=0)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Image de galerie"
        verbose_name_plural = "Images de galerie"
        ordering = ["ordre", "cree_le"]

    def __str__(self):
        return f"Image #{self.pk} — {self.article.titre[:40]}"

    @property
    def source(self):
        if self.url_externe:
            return self.url_externe
        if self.image:
            return self.image.url
        return ""


class Commentaire(models.Model):
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="commentaires"
    )
    nom = models.CharField("Nom", max_length=100)
    courriel = models.EmailField("Adresse e-mail")
    contenu = models.TextField("Commentaire")
    approuve = models.BooleanField("Approuvé", default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Commentaire"
        verbose_name_plural = "Commentaires"
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom} — {self.article.titre[:40]}"


class Infolettre(models.Model):
    courriel = models.EmailField("Adresse e-mail", unique=True)
    actif = models.BooleanField("Abonnement actif", default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Abonné à l’infolettre"
        verbose_name_plural = "Abonnés à l’infolettre"

    def __str__(self):
        return self.courriel
