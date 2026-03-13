from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import (Article, ArticleImage, Category, Tag,
                     Comment, Newsletter)
from django.contrib.auth import get_user_model
class ArticleImageInline(admin.TabularInline):
    model   = ArticleImage
    extra   = 2
    fields  = ('image', 'caption', 'order')
    ordering= ('order',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('colored_name', 'slug', 'icon', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

    def colored_name(self, obj):
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;border-radius:4px">{}</span>',
            obj.color, obj.name)
    colored_name.short_description = "Catégorie"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display  = ('title_col', 'category_badge', 'author', 'status_badge',
                     'is_breaking', 'views', 'reading_time', 'published_at')
    list_filter   = ('status', 'is_breaking', 'category', 'published_at')
    search_fields = ('title', 'excerpt', 'content')
    prepopulated_fields = {'slug': ('title',)}
    # autocomplete_fields = ('author',)
    filter_horizontal = ('tags',)
    date_hierarchy = 'published_at'
    inlines       = [ArticleImageInline]
    save_on_top   = True
    list_per_page = 25
    actions       = ['publish_articles', 'feature_articles', 'draft_articles', 'mark_breaking', 'unmark_breaking']

    fieldsets = (
        ('📝 Contenu principal', {
            'fields': ('title', 'slug', 'subtitle', 'author', 'category', 'tags',
                       'excerpt', 'content')
        }),
        ('🖼️ Image de couverture', {
            'fields': ('cover_image', 'cover_image_url'),
            'description': "Si l'URL externe est renseignée, elle prend la priorité sur l'image uploadée."
        }),
        ('🎬 Vidéo', {
            'fields': ('video_type', 'video_url', 'video_file'),
            'description': "Choisissez le type de vidéo puis renseignez le champ correspondant."
        }),
        ('📊 Publication', {
            'fields': ('status', 'is_breaking')
        }),
        ('🔍 SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )


    def save_model(self, request, obj, form, change):
        # Génération automatique du résumé si vide
        super().save_model(request, obj, form, change)
        
        
    def title_col(self, obj):
        return format_html('<strong>{}</strong>', obj.title[:60])
    title_col.short_description = "Titre"

    def category_badge(self, obj):
        if obj.category:
            return format_html(
                '<span style="background:{};color:#fff;padding:1px 8px;border-radius:4px;font-size:11px">{}</span>',
                obj.category.color, obj.category.name)
        return '—'
    category_badge.short_description = "Catégorie"

    def status_badge(self, obj):
        colors = {'draft': '#6c757d', 'published': '#198754', 'featured': '#E63946'}
        labels = {'draft': 'Brouillon', 'published': 'Publié', 'featured': 'À la une'}
        return format_html(
            '<span style="background:{};color:#fff;padding:1px 8px;border-radius:4px;font-size:11px">{}</span>',
            colors.get(obj.status, '#ccc'), labels.get(obj.status, obj.status))
    status_badge.short_description = "Statut"

    def publish_articles(self, request, qs):
        qs.update(status='published', published_at=timezone.now())
        self.message_user(request, f"{qs.count()} article(s) publié(s).")
    publish_articles.short_description = "✅ Publier les articles sélectionnés"

    def feature_articles(self, request, qs):
        qs.update(status='featured', published_at=timezone.now())
        self.message_user(request, f"{qs.count()} article(s) mis à la une.")
    feature_articles.short_description = "⭐ Mettre à la une"

    def draft_articles(self, request, qs):
        qs.update(status='draft')
        self.message_user(request, f"{qs.count()} article(s) repassé(s) en brouillon.")
    draft_articles.short_description = "📋 Repasser en brouillon"
    
    def mark_breaking(self, request, qs):
        qs.update(is_breaking=True)
        self.message_user(request, f"{qs.count()} article(s) marqué(s) comme Breaking News.")
    mark_breaking.short_description = "🔴 Marquer comme Breaking News"

    def unmark_breaking(self, request, qs):
        qs.update(is_breaking=False)
        self.message_user(request, f"{qs.count()} article(s) retiré(s) du Breaking News.")
    unmark_breaking.short_description = "⬜ Retirer du Breaking News"

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        User = get_user_model()
        if request.user.is_superuser:
            form.base_fields['author'].queryset = User.objects.all()
        elif hasattr(request.user, 'profile') and request.user.profile.role in ('station_manager', 'admin'):
            # Voit tous les journalistes et éditeurs
            form.base_fields['author'].queryset = User.objects.filter(
                profile__role__in=('journalist', 'content_editor', 'station_manager', 'admin')
            )
        else:
            # Journaliste/éditeur ne voit que lui-même
            form.base_fields['author'].queryset = User.objects.filter(pk=request.user.pk)
        return form
    
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ('name', 'article', 'approved', 'created_at')
    list_filter   = ('approved',)
    list_editable = ('approved',)
    search_fields = ('name', 'email', 'content')
    actions       = ['approve_comments']

    def approve_comments(self, request, qs):
        qs.update(approved=True)
        self.message_user(request, f"{qs.count()} commentaire(s) approuvé(s).")
    approve_comments.short_description = "✅ Approuver"


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('email', 'active', 'created_at')
    list_filter  = ('active',)
    search_fields= ('email',)


