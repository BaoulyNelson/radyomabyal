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


class Category(models.Model):
    name        = models.CharField("Nom", max_length=100, unique=True)
    slug        = models.SlugField(unique=True, blank=True)
    description = models.TextField("Description", blank=True)
    color       = models.CharField("Couleur (hex)", max_length=7, default="#E63946",
                                   help_text="Ex: #E63946")
    icon        = models.CharField("Icône Bootstrap", max_length=50, default="bi-newspaper",
                                   help_text="Ex: bi-globe, bi-lightning")
    order       = models.PositiveIntegerField("Ordre", default=0)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('news:category', kwargs={'slug': self.slug})


class Tag(models.Model):
    name = models.CharField("Étiquette", max_length=50, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Étiquette"
        verbose_name_plural = "Étiquettes"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


def article_cover_path(instance, filename):
    ext = filename.rsplit('.', 1)[-1]
    return f"articles/covers/{uuid.uuid4().hex}.{ext}"


def article_video_path(instance, filename):
    ext = filename.rsplit('.', 1)[-1]
    return f"articles/videos/{uuid.uuid4().hex}.{ext}"


class Article(models.Model):
    STATUS_CHOICES = [
        ('draft',     'Brouillon'),
        ('published', 'Publié'),
        ('featured',  'À la une'),
    ]
    VIDEO_TYPE_CHOICES = [
        ('none',     'Aucune vidéo'),
        ('url',      'Vidéo via URL (YouTube/Vimeo)'),
        ('upload',   'Vidéo uploadée'),
    ]

    title          = models.CharField("Titre", max_length=250)
    slug           = models.SlugField(max_length=260, unique=True, blank=True)
    
    subtitle       = models.CharField("Sous-titre / Accroche", max_length=350, blank=True)
    author         = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                       verbose_name="Auteur", related_name='articles')
    category       = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True,
                                       verbose_name="Catégorie", related_name='articles')
    tags           = models.ManyToManyField(Tag, blank=True, verbose_name="Étiquettes")

    # ─── Image de couverture ──────────────────────────────────────────────────
    cover_image    = models.ImageField("Image de couverture (upload)",
                                       upload_to=article_cover_path, blank=True, null=True)
    cover_image_url= models.URLField("Image de couverture (URL externe)",max_length=1000, blank=True,
                                     help_text="Si renseignée, elle remplace l'image uploadée.")

    # ─── Contenu éditorial ────────────────────────────────────────────────────
    excerpt        = models.TextField("Résumé / Chapeau", max_length=500, blank=True)
    content        = RichTextUploadingField("Contenu")

    # ─── Vidéo ────────────────────────────────────────────────────────────────
    video_type     = models.CharField("Type de vidéo", max_length=10,
                                      choices=VIDEO_TYPE_CHOICES, default='none')
    video_url      = models.URLField("URL de la vidéo (YouTube / Vimeo)", blank=True,
                                     help_text="Collez l'URL publique (pas l'embed).")
    video_file     = models.FileField("Fichier vidéo", upload_to=article_video_path,
                                      blank=True, null=True)

    # ─── Statut & dates ───────────────────────────────────────────────────────
    status         = models.CharField("Statut", max_length=15,
                                      choices=STATUS_CHOICES, default='draft')
    is_breaking    = models.BooleanField("Breaking News", default=False)
    views          = models.PositiveIntegerField("Vues", default=0, editable=False)
    reading_time   = models.PositiveSmallIntegerField("Temps de lecture (min)", default=0,
                                                      editable=False)
    published_at   = models.DateTimeField("Date de publication", blank=True, null=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    # ─── SEO ──────────────────────────────────────────────────────────────────
    meta_title       = models.CharField("Meta Title", max_length=100, blank=True)
    meta_description = models.CharField("Meta Description", max_length=300, blank=True)

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ['-published_at', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:250]
            slug = base
            n = 1
            while Article.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        # Calcul automatique du temps de lecture
        import re
        words = len(re.findall(r'\w+', self.content or ''))
        self.reading_time = max(1, words // 200)

        
        # Résumé automatique si vide
        if not self.excerpt and self.content:
            texte_propre = html.unescape(strip_tags(self.content))  # supprime les balises + décode les entités HTML
            self.excerpt = Truncator(texte_propre).chars(150)
            
        # 🔥 Gestion automatique de la date de publication
        if self.status in ['published', 'featured'] and not self.published_at:
            self.published_at = timezone.now()        
        super().save(*args, **kwargs)  # ← ne jamais oublier cette ligne
        
        
    def get_absolute_url(self):
        return reverse('news:article_detail', kwargs={'slug': self.slug})

    @property
    def cover(self):
        """Retourne l'URL de l'image de couverture (externe en priorité)."""
        if self.cover_image_url:
            return self.cover_image_url
        if self.cover_image:
            return self.cover_image.url
        return None

    @property
    def embed_video_url(self):
        """Convertit l'URL publique YouTube/Vimeo en URL d'embed propre."""
        url = self.video_url.strip() if self.video_url else ''
        if not url:
            return None
        import re
        # YouTube
        yt = re.search(
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([A-Za-z0-9_\-]{11})',
            url)
        if yt:
            return f"https://www.youtube-nocookie.com/embed/{yt.group(1)}?rel=0&modestbranding=1"
        # Vimeo
        vm = re.search(r'vimeo\.com/(\d+)', url)
        if vm:
            return f"https://player.vimeo.com/video/{vm.group(1)}?color=E63946"
        # URL déjà embed ou autre
        return url


def article_image_path(instance, filename):
    ext = filename.rsplit('.', 1)[-1]
    return f"articles/gallery/{uuid.uuid4().hex}.{ext}"


class ArticleImage(models.Model):
    """Galerie d'images supplémentaires liées à un article (comme Facebook)."""
    article   = models.ForeignKey(Article, on_delete=models.CASCADE,
                                  related_name='gallery_images')
    image     = models.ImageField("Image", upload_to=article_image_path)
    caption   = models.CharField("Légende", max_length=250, blank=True)
    order     = models.PositiveSmallIntegerField("Ordre", default=0)
    created_at= models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Image de galerie"
        verbose_name_plural = "Images de galerie"
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"Image #{self.pk} — {self.article.title[:40]}"


class Comment(models.Model):
    article    = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    name       = models.CharField("Nom", max_length=100)
    email      = models.EmailField("Email")
    content    = models.TextField("Commentaire")
    approved   = models.BooleanField("Approuvé", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Commentaire"
        verbose_name_plural = "Commentaires"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.article.title[:40]}"


class Newsletter(models.Model):
    email      = models.EmailField(unique=True)
    active     = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Abonné newsletter"
        verbose_name_plural = "Abonnés newsletter"

    def __str__(self):
        return self.email


