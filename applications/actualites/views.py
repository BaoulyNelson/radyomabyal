from django.contrib import messages

from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q, F
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Article, Categorie, Etiquette, Commentaire, Infolettre
from django.db.models import Prefetch
from applications.noyau.models import StationSettings


def accueil(request):
    config = StationSettings.obtenir_configuration()

    # 🎯 À la une la plus récente, sinon article publié le plus récent
    hero = (
        Article.objects.filter(statut="a_la_une")
        .select_related("categorie", "auteur")
        .order_by("-publie_le")
        .first()
        or Article.objects.filter(statut="publie")
        .select_related("categorie", "auteur")
        .order_by("-publie_le")
        .first()
    )

    urgentes = Article.objects.filter(actualite_urgente=True).order_by("-publie_le")[:8]
    dernieres = (
        Article.objects.filter(statut__in=["publie", "a_la_une"])
        .select_related("categorie", "auteur")
        .order_by("-publie_le")
    )
    politique = _articles_rubrique("politique")
    economie = _articles_rubrique("economie")
    technologie = _articles_rubrique("technologie")
    sport = _articles_rubrique("sport")
    culture = _articles_rubrique("culture")
    categories = Categorie.objects.all()
    paginator = Paginator(dernieres, 12)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "actualites/accueil.html",
        {
            "config": config,
            "hero": hero,
            "urgentes": urgentes,
            "page_articles": page,
            "categories": categories,
            "politique": politique,
            "economie": economie,
            "technologie": technologie,
            "sport": sport,
            "culture": culture,
        },
    )


def _articles_rubrique(identifiant, nombre=4):
    return (
        Article.objects.filter(
            categorie__identifiant=identifiant, statut__in=["publie", "a_la_une"]
        )
        .select_related("categorie", "auteur")
        .order_by("-publie_le")[:nombre]
    )


def detail_article(request, identifiant):
    article = get_object_or_404(
        Article.objects.select_related("categorie", "auteur").prefetch_related(
            "etiquettes",
            "images_galerie",
            Prefetch(
                "commentaires",
                queryset=Commentaire.objects.filter(approuve=True),
                to_attr="commentaires_approuves",
            ),
        ),
        identifiant=identifiant,
        statut__in=["publie", "a_la_une"],
    )

    # Incrémenter les vues
    Article.objects.filter(pk=article.pk).update(vues=F("vues") + 1)

    related = (
        Article.objects.filter(
            categorie=article.categorie, statut__in=["publie", "a_la_une"]
        )
        .exclude(pk=article.pk)
        .order_by("-publie_le")[:6]
    )

    return render(
        request,
        "actualites/article.html",
        {
            "article": article,
            "articles_lies": related,
            "commentaires": article.commentaires_approuves,
        },
    )


def afficher_categorie(request, identifiant):
    categorie = get_object_or_404(Categorie, identifiant=identifiant)
    articles = (
        Article.objects.filter(categorie=categorie, statut__in=["publie", "a_la_une"])
        .select_related("auteur")
        .order_by("-publie_le")
    )
    paginator = Paginator(articles, 12)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "actualites/categorie.html",
        {
            "categorie": categorie,
            "page_articles": page,
        },
    )


def afficher_etiquette(request, identifiant):
    etiquette = get_object_or_404(Etiquette, identifiant=identifiant)
    articles = (
        Article.objects.filter(etiquettes=etiquette, statut__in=["publie", "a_la_une"])
        .select_related("categorie", "auteur")
        .order_by("-publie_le")
    )
    paginator = Paginator(articles, 12)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "actualites/etiquette.html",
        {"etiquette": etiquette, "page_articles": page},
    )


def rechercher(request):
    recherche = request.GET.get("recherche", "").strip()
    articles = Article.objects.none()
    if recherche:
        articles = (
            Article.objects.filter(
                Q(titre__icontains=recherche)
                | Q(contenu__icontains=recherche)
                | Q(extrait__icontains=recherche),
                statut__in=["publie", "a_la_une"],
            )
            .select_related("categorie", "auteur")
            .order_by("-publie_le")
        )
    paginator = Paginator(articles, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "actualites/recherche.html",
        {"recherche": recherche, "page_articles": page},
    )


@require_POST
def ajouter_commentaire(request, identifiant):
    article = get_object_or_404(
        Article, identifiant=identifiant, statut__in=["publie", "a_la_une"]
    )

    nom = request.POST.get("nom", "").strip()
    courriel = request.POST.get("courriel", "").strip()
    contenu = request.POST.get("contenu", "").strip()

    if not nom or not courriel or not contenu:
        messages.error(request, "Tous les champs sont obligatoires.")
        return redirect(article.obtenir_url_absolue() + "#comments")

    # Création du commentaire (non approuvé par défaut)
    Commentaire.objects.create(
        article=article, nom=nom, courriel=courriel, contenu=contenu
    )

    messages.success(
        request, "Votre commentaire a été envoyé et sera publié après validation."
    )

    return redirect(article.obtenir_url_absolue() + "#comments")


@require_POST
def inscrire_infolettre(request):
    courriel = request.POST.get("courriel", "").strip()
    if courriel:
        Infolettre.objects.get_or_create(courriel=courriel)
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True})
    return redirect(request.META.get("HTTP_REFERER", "/"))
