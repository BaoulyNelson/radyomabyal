"""
Management command : scrappe 5 articles par site chaque jour
Place ce fichier dans : news/management/commands/scraper_articles.py

Installation des dépendances (console PythonAnywhere) :
    pip install newspaper3k requests beautifulsoup4 lxml Pillow

Tâche planifiée PythonAnywhere (Daily) :
    python /home/baoulynelson/radyomabyal/manage.py scraper_articles
    python manage.py scraper_articles
    python manage.py scraper_articles --source="Passion Infos Plus"
    python manage.py scraper_articles --source="Ayibopost"
    python manage.py scraper_articles --source="Gazette Haïti - International"
    python manage.py scraper_articles --source="Haiti24"
    python manage.py scraper_articles --source="La Croix"
    python manage.py scraper_articles --source="Le Nouvelliste"
    python manage.py scraper_articles --source="Metropole Haiti"
    python manage.py scraper_articles --source="La Croix - Sport"
    python manage.py scraper_articles --source="La Croix - Économie"
    python manage.py scraper_articles --source="01net"
    python manage.py scraper_articles --source="Numerama"
    python manage.py scraper_articles --source="Le Nouvelliste - Sport"
    python manage.py scraper_articles --source="Le Nouvelliste - Culture"
    python manage.py scraper_articles --source="Haiti Channel Network - Sécurité"
    python manage.py scraper_articles --source="GPL Media - Culture"
    python manage.py scraper_articles --source="GPL Media - Économie"
    python manage.py scraper_articles --source="GPL Media - Société"
    python manage.py scraper_articles --source="Regi Magazine - Économie"
    python manage.py scraper_articles --source="Regi Magazine - Politique"
    python manage.py scraper_articles --source="Regi Magazine - Sport"
    python manage.py scraper_articles --source="Regi Magazine - International"
    python manage.py scraper_articles --source="Regi Magazine - Culture"
"""

import logging
import requests
from datetime import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from bs4 import BeautifulSoup

# ── Imports des modèles ──────────────────────────────────────────────────────
from news.models import Article, Category
from core.models import StationSettings
from django.contrib.auth import get_user_model
from django.utils.timezone import now, make_naive
import pytz
from datetime import timedelta
from langdetect import detect, LangDetectException


# ── Optionnel : newspaper3k pour extraction propre ───────────────────────────
try:
    from newspaper import Article as NewspaperArticle
    HAS_NEWSPAPER = True
except ImportError:
    HAS_NEWSPAPER = False

User = get_user_model()
logger = logging.getLogger(__name__)

# ════════════════════════════════════════════════════════════════════════════
#  Configuration des sources
# ════════════════════════════════════════════════════════════════════════════
SOURCES = [
    {
        "name":            "Le Nouvelliste - Politique",
        "url":             "https://lenouvelliste.com/",
        "rss":             None,
        "scrape_selector": "a[href^='/article/']",
        "language":        "fr",
        "category":        "Politique",
        "ticker":          False,
        "fetch_image":     True,
    },
    {
        "name":            "Le Nouvelliste - Sport",
        "url":             "https://lenouvelliste.com/sport",
        "rss":             None,
        "scrape_selector": "a[href^='/article/']",
        "language":        "fr",
        "category":        "Sport",
        "ticker":          False,
        "fetch_image":     True,
    },
    {
        "name":            "Le Nouvelliste - Culture",
        "url":             "https://lenouvelliste.com/culture",
        "rss":             None,
        "scrape_selector": "a[href^='/article/']",
        "language":        "fr",
        "category":        "Culture",
        "ticker":          False,
        "fetch_image":     True,
    },
    {
        "name":        "GPL Media - Culture",
        "url":         "https://gplmedialibre.com/category/culture/",
        "rss":         "https://gplmedialibre.com/category/culture/feed/",
        "language":    "fr",
        "category":    "Culture",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "GPL Media - Économie",
        "url":         "https://gplmedialibre.com/category/economie/",
        "rss":         "https://gplmedialibre.com/category/economie/feed/",
        "language":    "fr",
        "category":    "Économie",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "GPL Media - Société",
        "url":         "https://gplmedialibre.com/category/societe/",
        "rss":         "https://gplmedialibre.com/category/societe/feed/",
        "language":    "fr",
        "category":    "Société",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "Ayibopost",
        "rss":         "https://ayibopost.com/feed/",
        "exclude_url": "non_fr",   # ← valeur quelconque, sert juste à activer le filtre
        "lang_filter": True,       # ← plus explicite
        "language":    "fr",
        "category":    "Société",
        "ticker":      False,
        "fetch_image": True,
    },

        {
        "name":            "Gazette Haïti - International",
        "url":             "https://gazettehaiti.com/taxonomy/term/9",
        "rss":             None,
        "scrape_selector": "a[href*='/node/']",
        "language":        "fr",
        "category":        "International",
        "ticker":          False,
        "fetch_image":     True,
    },
    {
        "name":        "Haiti24",
        "url":         "https://haiti24.net/",
        "rss":         "https://haiti24.net/feed/",
        "language":    "fr",
        "category":    "Politique",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":            "Metropole Haiti",
        "url":             "https://www.metropolehaiti.com/",
        "rss":             None,
        "scrape_selector": "h2 a, h3 a, .titre a, .entry-title a",
        "language":        "fr",
        "category":        "Société",
        "ticker":          False,
        "fetch_image":     True,
    },
    {
        "name":        "La Croix - International",
        "url":         "https://www.la-croix.com/",
        "rss":         "https://www.la-croix.com/rss/monde",
        "language":    "fr",
        "category":    "International",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "La Croix - Sport",
        "url":         "https://www.la-croix.com/sport",
        "rss":         "https://www.la-croix.com/rss/sport",
        "language":    "fr",
        "category":    "Sport",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "La Croix - Économie",
        "url":         "https://www.la-croix.com/economie",
        "rss":         "https://www.la-croix.com/rss/economie",
        "language":    "fr",
        "category":    "Économie",
        "ticker":      False,
        "fetch_image": True,
    },

    {
        "name":        "01net",
        "url":         "https://www.01net.com/",
        "rss":         "https://www.01net.com/rss/",
        "language":    "fr",
        "category":    "Technologie",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "Numerama",
        "url":         "https://www.numerama.com/",
        "rss":         "https://www.numerama.com/feed/",
        "language":    "fr",
        "category":    "Technologie",
        "ticker":      False,
        "fetch_image": True,
    },
    {
        "name":        "Passion Infos Plus",
        "url":         "https://passioninfosplus.com/category/actualite/",
        "rss":         "https://passioninfosplus.com/feed/",
        "language":    "fr",
        "category":    "Politique",
        "ticker":      True,
        "fetch_image": True,
    },
    {
    "name":        "Haiti Channel Network - Sécurité",
    "url":         "https://haitichannelnetwork.com/category/securite-insecurite/",
    "rss":         "https://haitichannelnetwork.com/category/securite-insecurite/feed/",
    "language":    "fr",
    "category":    "Sécurité",
    "ticker":      False,
    "fetch_image": True,
},
    
{
    "name":        "Regi Magazine - Économie",
    "url":         "https://regimagazine.com/category/economie/",
    "rss":         "https://regimagazine.com/category/economie/feed/",
    "language":    "fr",
    "category":    "Économie",
    "ticker":      False,
    "fetch_image": True,
},
{
    "name":        "Regi Magazine - Politique",
    "url":         "https://regimagazine.com/category/politique/",
    "rss":         "https://regimagazine.com/category/politique/feed/",
    "language":    "fr",
    "category":    "Politique",
    "ticker":      False,
    "fetch_image": True,
},
{
    "name":        "Regi Magazine - Sport",
    "url":         "https://regimagazine.com/category/sport/",
    "rss":         "https://regimagazine.com/category/sport/feed/",
    "language":    "fr",
    "category":    "Sport",
    "ticker":      False,
    "fetch_image": True,
},
{
    "name":        "Regi Magazine - International",
    "url":         "https://regimagazine.com/category/international/",
    "rss":         "https://regimagazine.com/category/international/feed/",
    "language":    "fr",
    "category":    "International",
    "ticker":      False,
    "fetch_image": True,
},
{
    "name":        "Regi Magazine - Culture",
    "url":         "https://regimagazine.com/category/culture/",
    "rss":         "https://regimagazine.com/category/culture/feed/",
    "language":    "fr",
    "category":    "Culture",
    "ticker":      False,
    "fetch_image": True,
},
]

ARTICLES_PAR_SOURCE  = 5
TICKER_SOURCE_NAME   = "Passion Infos Plus"   # source utilisée pour le fil d'alerte

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept":          "application/rss+xml, application/xml, text/xml, text/html, */*",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
}


# ════════════════════════════════════════════════════════════════════════════
#  Helpers
# ════════════════════════════════════════════════════════════════════════════

def get_or_create_category(name: str):
    cat, _ = Category.objects.get_or_create(
        name=name,
        defaults={"slug": slugify(name), "color": "#dd3409"},
    )
    return cat


def get_bot_user():
    user, _ = User.objects.get_or_create(
        username="radyomabyalfm",
        defaults={"first_name": "Radio", "last_name": "MarbialFM", "is_active": True},
    )
    return user


def parse_rss(rss_url: str, limit: int = ARTICLES_PAR_SOURCE, exclude_url: str = None) -> list:
    """Récupère les N premiers articles d'un flux RSS."""
    try:
        resp = requests.get(rss_url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("RSS inaccessible %s : %s", rss_url, exc)
        return []

    soup  = BeautifulSoup(resp.content, "xml")
    items = soup.find_all("item")  # ← retire [:limit] ici, on trie d'abord

    results = []
    for item in items:
        title   = item.find("title")
        link    = item.find("link")
        desc    = item.find("description")
        pub     = item.find("pubDate")
        encl    = item.find("enclosure")           # image jointe dans le RSS
        media   = item.find("media:content")       # image media:content

        if not title or not link:
            continue

        # ── Exclut les URLs contenant un motif donné (ex: articles anglais) ──
        link_url = link.text.strip()

        # ── Filtre par langue ────────────────────────────────────────────
        if exclude_url:  # on réutilise le paramètre pour activer le filtre langue
            try:
                langue = detect(title.text.strip())
                if langue != "fr":
                    continue  # ignore les articles non-français
            except LangDetectException:
                pass  # si détection impossible, on garde l'article

        pub_date = now().replace(tzinfo=None)
        if pub:
            for fmt in ["%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S GMT"]:
                try:
                    pub_date = datetime.strptime(pub.text.strip(), fmt)
                    if pub_date.tzinfo is not None:
                        pub_date = pub_date.replace(tzinfo=None)
                    break
                except ValueError:
                    continue
        # ── Jamais dans le futur (décalage UTC/Europe) ───────────────────
        if pub_date > datetime.now():
            pub_date = datetime.now()          # ← AJOUTER


        # ── Récupération de l'image depuis le RSS ────────────────────────────
        image_url = ""
        if encl and encl.get("type", "").startswith("image"):
            image_url = encl.get("url", "")
        elif media and media.get("url"):
            image_url = media.get("url", "")
        elif desc:
            desc_soup = BeautifulSoup(desc.text, "html.parser")
            img = desc_soup.find("img")
            if img:
                image_url = img.get("src", "")

        results.append({
            "title":          title.text.strip(),
            "url":            link_url,
            "published_date": pub_date,
            "excerpt":        BeautifulSoup(desc.text, "html.parser").get_text()[:300]
                              if desc else "",
            "image_url":      image_url,
        })

    # Trie par date décroissante (plus récent en premier)
    results.sort(key=lambda x: x["published_date"], reverse=True)
    return results[:limit]

def scrape_direct(site_url: str, selector: str, limit: int = ARTICLES_PAR_SOURCE) -> list:
    """Scrape la page d'accueil quand il n'y a pas de RSS."""
    try:
        resp = requests.get(site_url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        soup  = BeautifulSoup(resp.content, "html.parser")
        seen  = set()
        links = []

        for a in soup.select(selector):
            href = a.get("href", "").strip()

            # ── Extraction intelligente du titre ────────────────────────────
            heading = a.find(["h1", "h2", "h3", "h4"])
            if heading:
                # Priorité : balise titre enfant (cas Le Nouvelliste)
                title = heading.get_text(strip=True)
            else:
                # Fallback : premier nœud texte direct (évite de concaténer
                # badge + titre + chapeau)
                title = next(
                    (t.strip() for t in a.strings if t.strip() and len(t.strip()) > 5),
                    a.get_text(strip=True)
                )

            if not href or not title or len(title) < 10:
                continue

            # ── Titre trop long = c'est probablement du texte parasite ──────
            if len(title) > 250:
                title = title[:250]

            if href.startswith("/"):
                from urllib.parse import urlparse
                base = urlparse(site_url)
                href = f"{base.scheme}://{base.netloc}{href}"
            elif not href.startswith("http"):
                continue

            if href in seen:
                continue
            seen.add(href)

            links.append({
                "title":          title,
                "url":            href,
                "published_date": datetime.now(),
                "excerpt":        "",
                "image_url":      "",
            })

            if len(links) >= limit:
                break

        return links


    except Exception as exc:
        logger.warning("Scraping direct échoué %s : %s", site_url, exc)
        return []

def fetch_numerama_content(url: str) -> tuple:
    """
    Extrait le contenu d'un article Numerama (WordPress).
    Retourne (content_html, image_url).
    """
    # Paragraphes à supprimer (blocs parasites insérés dans l'article)

    # Paragraphes à supprimer (blocs parasites insérés dans l'article)
    SKIP_PARAGRAPHS = [
        "Résumé par IA, vérifié par Numerama",
        "Nous générons pour vous un résumé",
            # bloc cookies / youtube
        "Ce contenu est bloqué car vous n’avez pas accepté les cookies",
        "Ce contenu est fourni par YouTube",
        "Pour pouvoir le visualiser, vous devez accepter l’usage",
        "vos données qui pourront être utilisées",
        "vous permettre de visualiser et de partager des contenus",
        "favoriser le développement et l’amélioration des produits",
        "vous afficher des publicités personnalisées",
        "vous définir un profil publicitaire personnalisé",
        "mesurer la performance des publicités",
        "mesurer l’audience de ce site",
        "En cliquant sur « J’accepte tout »",
        "Ce contenu est bloqué car vous n'avez pas accepté les cookies et autres traceurs.",
        "Ce contenu est fourni par YouTube.",
        "Vous gardez la possibilité de retirer votre consentement",
        "Recevez tous les soirs un résumé",         # newsletter
        "Toute l'actu tech en un clin d'œil",       # promo app
        "Ajoutez Numerama à votre écran d'accueil", # déjà dans CUT_AFTER mais sécurité
        "Crédit photo de la une",
       
    ]
    CUT_AFTER_LOCAL = [
        "Zéro publicité, fonctions avancées",
        "Découvrez les nombreux avantages de Numerama+",
        "Vous avez lu",                              # "Vous avez lu 0 articles..."
        "Tout le monde n'a pas les moyens de payer",
        "voici trois bonnes raisons de soutenir",
        "Merci à nos Fondateurs",
    ]

    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        # ── Image : og:image est fiable, ld+json retourne un @id inutilisable ──
        image_url = ""
        og_img = soup.find("meta", property="og:image")
        if og_img:
            image_url = og_img.get("content", "")

        # ── Contenu : <article> contient tout ───────────────────────────────
        article = soup.find("article")
        if not article:
            logger.warning("Numerama : pas de <article> pour %s", url)
            return "", ""

        html_parts = []
        for p in article.find_all("p"):
            text = p.get_text(strip=True)

            if not text or len(text) < 40:
                continue

            # Stop définitif dès qu'on atteint le mur Numerama+
            if any(marker in text for marker in CUT_AFTER_LOCAL):
                break

            # Saute les blocs parasites (IA summary, cookies, newsletter)
            if any(marker in text for marker in SKIP_PARAGRAPHS):
                continue

            # Saute les titres d'articles liés (courts, sans verbe, souvent > 80 chars
            # mais sans ponctuation → heuristique : pas de point/virgule/deux-points)
            if len(text) < 120 and not any(c in text for c in ".,:;!?"):
                continue

            html_parts.append(str(p))

        logger.info("Numerama : %d paragraphe(s) — %s", len(html_parts), url)
        return "\n".join(html_parts), image_url

    except Exception as exc:
        logger.warning("fetch_numerama_content échoué %s : %s", url, exc)
        return "", ""
        

def fetch_full_content(url: str, language: str = "fr") -> tuple:
    """
    Retourne (content_html, image_url).
    Utilise newspaper3k si disponible, sinon BeautifulSoup.
    Le contenu retourné est du HTML avec balises <p>, <strong>, etc.
    """
    if "numerama.com" in url:
        return fetch_numerama_content(url)
    image_url = ""

    if HAS_NEWSPAPER:
        try:
            art = NewspaperArticle(url, language=language)
            art.download()
            art.parse()
            if art.text:
                # Enveloppe chaque paragraphe dans une balise <p>
                paragraphs = [
                    f"<p>{p.strip()}</p>"
                    for p in art.text.split("\n\n")
                    if p.strip()
                ]
                html_content = "\n".join(paragraphs)
                return html_content, (art.top_image or "")
        except Exception as exc:
            logger.warning("newspaper3k failed for %s : %s", url, exc)

    # Fallback BeautifulSoup
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")

        # Cherche l'image principale (og:image ou première <img>)
        og_img = soup.find("meta", property="og:image")
        if og_img:
            image_url = og_img.get("content", "")
        else:
            img = soup.find("img", src=True)
            if img:
                image_url = img["src"]

        # Supprime les balises inutiles
        for tag in soup(["nav", "header", "footer", "aside", "script", "style"]):
            tag.decompose()

        # Conserve le HTML des <p> valides (texte > 40 chars)
        paragraphs = soup.find_all("p")
        html_parts = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 40:
                # Garde uniquement les balises inline utiles pour CKEditor
                for tag in p.find_all(True):
                    if tag.name not in ["strong", "em", "a", "br", "span"]:
                        tag.unwrap()
                html_parts.append(str(p))

        html_content = "\n".join(html_parts)
        return html_content, image_url

    except Exception as exc:
        logger.warning("BS4 fetch failed for %s : %s", url, exc)
        return "", ""
    
    
def clean_content(content: str) -> str:
    """Supprime les répétitions et messages indésirables."""

    # ── Phrases à SUPPRIMER sans couper le reste
    #    (apparaissent au début ou au milieu de l'article)
    remove_only = [
        # Numerama — bannière newsletter en haut
        "Recevez tous les soirs un résumé de l\u2019actu importante avec Le Récap\u2019",
        "Résumé par IA, vérifié par Numerama",
        "Si vous avez déjà créé un compte",
        "Connectez-vous",
        "Pas encore de compte",
        "Inscrivez-vous",
        # ← ajouter ces lignes
        ", connectez-vous pour lire la suite de cet article. ?",
        "connectez-vous pour lire la suite de cet article. ?",
        "connectez-vous pour lire la suite de cet article.",
        "pour lire la suite de cet article",
        "connectez-vous pour lire la suite de cet article. ?",
        "► AyiboPost s’engage à diffuser des informations précises. Si vous repérez une faute ou une erreur quelconque, merci de nous en informer à l’adresse suivante : hey@ayibopost.com",
        "Toutes Les Dernières Informations Du Monde Avec Passion Info Plus , Pour toute Offre promotionnelle veuiller nous Contacter.",
        "Ne ratez aucune information importante ! Suivez dès maintenant notre chaîne WhatsApp.",
        "Your email address will not be published. Required fields are marked with *",
        # 01net — bandeau en haut
        "👉🏻 Suivez l'actualité tech en temps réel : ajoutez 01net à vos sources sur Google, et abonnez-vous à notre canal WhatsApp.",
    ]

    # ── Phrases qui SIGNALENT LA FIN du contenu utile
    #    (tout ce qui suit est du bruit : login, pub, commentaires...)
    unwanted = [
        # Le Nouvelliste
        "Si vous avez déjà créé un compte",
        "Pas encore de compte",
        # Numerama
        "Zéro publicité, fonctions avancées",
        "Découvrez les nombreux avantages de Numerama+",
        "Vous avez lu 0 articles sur Numerama",
        "pour lire la suite de cet article",
        "Tout le monde n'a pas les moyens de payer",
        "voici trois bonnes raisons de soutenir",
        "► AyiboPost s’engage à diffuser des informations précises. Si vous repérez une faute ou une erreur quelconque, merci de nous en informer à l’adresse suivante : hey@ayibopost.com",
        "Ajoutez Numerama à votre écran d'accueil",
        "Pour ne rien manquer de l'actualité, suivez Numerama",
        "Crédit photo de la une",
        "Bénéficiez de nombreux avantages en devenant",
        # The Conversation
        "Cet article est republié à partir de The Conversation",
        "Your email address will not be published. Required fields are marked with *",
        # 01net — section commentaires
        "Votre adresse e-mail ne sera pas publiée. Les champs obligatoires sont indiqués avec *",
        "En publiant votre commentaire, vous acceptez que vos données soient utilisées conformément à notre politique de confidentialité.",
        "Enregistrer mon nom, mon e-mail et mon site dans le navigateur pour mon prochain commentaire.",
    ]

    # 1️⃣ Supprime les phrases parasites sans couper le contenu
    for phrase in remove_only:
        content = content.replace(phrase, "")

    # 2️⃣ Coupe au premier signal de fin d'article
    for phrase in unwanted:
        if phrase in content:
            content = content[:content.index(phrase)]

    # 3️⃣ Supprime les paragraphes <p> dupliqués (HTML)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(content, "html.parser")
    seen = set()
    for tag in soup.find_all("p"):
        text = tag.get_text(strip=True)
        if text in seen:
            tag.decompose()
        elif text:
            seen.add(text)

    return str(soup).strip()


def make_unique_slug(base_slug: str) -> str:
    slug = base_slug[:240]
    n = 1
    while Article.objects.filter(slug=slug).exists():
        slug = f"{base_slug[:235]}-{n}"
        n += 1
    return slug


def update_breaking_ticker(titles: list):
    """
    Met à jour le fil d'alerte dans StationSettings.
    Remplace les titres existants par les nouveaux.
    """
    if not titles:
        return
    ticker_text = " | ".join(titles)
    settings = StationSettings.objects.first()
    if settings:
        settings.breaking_ticker = ticker_text
        settings.save(update_fields=["breaking_ticker"])
        logger.info("Fil d'alerte mis à jour : %s", ticker_text[:80])
    else:
        logger.warning("Aucun StationSettings trouvé — fil d'alerte non mis à jour.")


# ════════════════════════════════════════════════════════════════════════════
#  Commande Django
# ════════════════════════════════════════════════════════════════════════════

class Command(BaseCommand):
    help = "Scrappe 5 articles par source, récupère les images et met à jour le fil d'alerte."

    def add_arguments(self, parser):
        parser.add_argument(
            "--publish",
            action="store_true",
            help="Publier directement au lieu de laisser en brouillon.",
        )
        parser.add_argument(
            "--source",
            type=str,
            help="Scrapper une seule source (ex: --source='Haiti24').",
        )

    def handle(self, *args, **options):
        bot      = get_bot_user()
        publish  = options["publish"]
        only_src = options.get("source")
        status   = "published" if publish else "draft"

        total_created = 0
        total_skipped = 0
        ticker_titles = []   # titres pour le fil d'alerte

        sources = [s for s in SOURCES if not only_src or s["name"] == only_src]

        for source in sources:
            self.stdout.write(f"\n📡 Source : {source['name']}")

            # ── Récupération des articles ───────────────────────────────────
            if source.get("rss"):
                items = parse_rss(source["rss"], exclude_url=source.get("exclude_url"))
            else:
                items = scrape_direct(
                    source["url"],
                    source.get("scrape_selector", "h2 a, h3 a"),
                )

            if not items:
                self.stdout.write(f"  ⚠️  Aucun article trouvé pour {source['name']}")

            category = get_or_create_category(source["category"])
            created  = 0

            for item in items:
     
                url   = item["url"]
                title = item["title"][:249]  # ← ajoute [:249] ici
                # ── Ignore les articles trop vieux (plus de 7 jours) ───────────────
                age_limite = datetime.now() - timedelta(days=10)
                if item["published_date"] and item["published_date"] < age_limite:
                    self.stdout.write(f"  ⏭  Trop ancien : {title[:60]}")
                    continue
                # ── Fil d'alerte ────────────────────────────────────────────
                if source.get("ticker"):
                    ticker_titles.append(title)

                # ── Évite les doublons ──────────────────────────────────────
                if Article.objects.filter(content__icontains=url).exists():
                    self.stdout.write(f"  ⏭  Déjà importé : {title[:60]}")
                    total_skipped += 1
                    continue

                # ── Contenu complet + image ─────────────────────────────────
                content, image_url = fetch_full_content(url, source["language"])
                content = clean_content(content) 

                # Priorité : image du RSS > image extraite du contenu
                if not image_url:
                    image_url = item.get("image_url", "")

                if not content:
                    self.stdout.write(f"  ⚠️  Contenu vide : {title[:60]}")
                    continue

                # ── Mention de la source en bas ─────────────────────────────
                source_mention = (
                    f"\n\n---\n"
                    f"*Source : [{source['name']}]({url})*\n"
                    f"*Importé automatiquement le {datetime.now().strftime('%d/%m/%Y')}*"
                )
                full_content = content + source_mention

                slug = make_unique_slug(slugify(title))

                # ── Création de l'article ───────────────────────────────────
                article_data = dict(
                    title        = title,
                    slug         = slug,
                    excerpt      = item["excerpt"],
                    content      = full_content,
                    author       = bot,
                    category     = category,
                    status       = status,
                    published_at = item["published_date"].replace(tzinfo=None) if publish else None,
                )

                # Ajoute l'URL de l'image si le modèle a le champ cover_image_url
          
                if image_url and source.get("fetch_image"):
                    article_data["cover_image_url"] = image_url[:500]  # ← tronquer à 500 chars

                Article.objects.create(**article_data)

                created       += 1
                total_created += 1
                img_info = f" 🖼️" if image_url else ""
                self.stdout.write(f"  ✅ Importé{img_info} : {title[:60]}")

            self.stdout.write(f"  → {created} article(s) créé(s) pour {source['name']}")

        # ── Mise à jour du fil d'alerte ─────────────────────────────────────
        if ticker_titles:
            update_breaking_ticker(ticker_titles[:ARTICLES_PAR_SOURCE])
            self.stdout.write(
                self.style.SUCCESS(
                    f"\n📢 Fil d'alerte mis à jour avec {len(ticker_titles[:ARTICLES_PAR_SOURCE])} titre(s)."
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"\n🎉 Terminé — {total_created} créé(s), {total_skipped} ignoré(s)."
            )
        )