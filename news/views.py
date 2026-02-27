from django.contrib import messages

from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q, F
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Article, Category, Tag, Comment, Newsletter
from django.db.models import F, Prefetch
from news.models import Comment
# Après
from core.models import StationSettings


def home(request):
    config    = StationSettings.get_settings()  # ← correction ici
    featured  = Article.objects.filter(status='featured').select_related('category','author')[:1]
    hero      = featured.first()
    breaking  = Article.objects.filter(is_breaking=True).order_by('-published_at')[:8]
    latest    = Article.objects.filter(status__in=['published','featured'])\
                    .select_related('category','author').order_by('-published_at')
    politics  = _cat_articles('politique')
    economy   = _cat_articles('economie')
    tech      = _cat_articles('technologie')
    sport     = _cat_articles('sport')
    culture   = _cat_articles('culture')
    categories= Category.objects.all()
    paginator = Paginator(latest, 12)
    page      = paginator.get_page(request.GET.get('page'))
    return render(request, 'news/home.html', {
        'config': config, 'hero': hero, 'breaking': breaking,
        'page_articles': page, 'categories': categories,
        'politics': politics, 'economy': economy,
        'tech': tech, 'sport': sport, 'culture': culture,
    })


def _cat_articles(slug, n=4):
    return Article.objects.filter(
        category__slug=slug, status__in=['published','featured']
    ).select_related('category','author').order_by('-published_at')[:n]




def article_detail(request, slug):
    article = get_object_or_404(
        Article.objects
        .select_related('category','author')
        .prefetch_related(
            'tags',
            'gallery_images',
            Prefetch(
                'comments',
                queryset=Comment.objects.filter(approved=True),
                to_attr='approved_comments'
            )
        ),
        slug=slug,
        status__in=['published','featured']
    )

    # Incrémenter les vues
    Article.objects.filter(pk=article.pk).update(views=F('views') + 1)

    related = Article.objects.filter(
        category=article.category,
        status__in=['published','featured']
    ).exclude(pk=article.pk).order_by('-published_at')[:6]

    return render(request, 'news/article_detail.html', {
        'article': article,
        'related': related,
        'comments': article.approved_comments,
    })


def category_view(request, slug):
    category  = get_object_or_404(Category, slug=slug)
    articles  = Article.objects.filter(
        category=category, status__in=['published','featured']
    ).select_related('author').order_by('-published_at')
    paginator = Paginator(articles, 12)
    page      = paginator.get_page(request.GET.get('page'))
    return render(request, 'news/category.html', {
        'category': category, 'page_articles': page,
    })


def tag_view(request, slug):
    tag      = get_object_or_404(Tag, slug=slug)
    articles = Article.objects.filter(
        tags=tag, status__in=['published','featured']
    ).select_related('category','author').order_by('-published_at')
    paginator = Paginator(articles, 12)
    page      = paginator.get_page(request.GET.get('page'))
    return render(request, 'news/tag.html', {'tag': tag, 'page_articles': page})


def search(request):
    q        = request.GET.get('q', '').strip()
    articles = Article.objects.none()
    if q:
        articles = Article.objects.filter(
            Q(title__icontains=q) | Q(content__icontains=q) | Q(excerpt__icontains=q),
            status__in=['published','featured']
        ).select_related('category','author').order_by('-published_at')
    paginator = Paginator(articles, 10)
    page      = paginator.get_page(request.GET.get('page'))
    return render(request, 'news/search.html', {'q': q, 'page_articles': page})




@require_POST
def add_comment(request, slug):
    article = get_object_or_404(
        Article,
        slug=slug,
        status__in=['published', 'featured']
    )

    name = request.POST.get('name', '').strip()
    email = request.POST.get('email', '').strip()
    content = request.POST.get('content', '').strip()

    if not name or not email or not content:
        messages.error(request, "Tous les champs sont obligatoires.")
        return redirect(article.get_absolute_url() + "#comments")

    # Création du commentaire (non approuvé par défaut)
    Comment.objects.create(
        article=article,
        name=name,
        email=email,
        content=content
    )

    messages.success(
        request,
        "Votre commentaire a été envoyé et sera publié après validation."
    )

    return redirect(article.get_absolute_url() + "#comments")


@require_POST
def newsletter_subscribe(request):
    email = request.POST.get('email', '').strip()
    if email:
        Newsletter.objects.get_or_create(email=email)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'ok': True})
    return redirect(request.META.get('HTTP_REFERER', '/'))
