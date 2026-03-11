"""
Commande de rattrapage : importe TOUS les articles Numerama des 3 derniers jours.
Place ce fichier dans : news/management/commands/scraper_numerama_rattrapage.py

Usage :
    python manage.py scraper_numerama_rattrapage
    python manage.py scraper_numerama_rattrapage --days=5
    python manage.py scraper_numerama_rattrapage --publish
    python manage.py scraper_numerama_rattrapage --section=tech
"""

import json
import logging
import requests
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils.timezone import now
from bs4 import BeautifulSoup

from news.models import Article, Category
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)

# ════════════════════════════════════════════════════════════════════════════
#  Sections Numerama disponibles (chacune a son propre flux RSS)
# ════════════════════════════════════════════════════════════════════════════
NUMERAMA_SECTIONS = {
    "tech":     "https://www.numerama.com/tech/feed/",
    "sciences": "https://www.numerama.com/sciences/feed/",
    "pop":      "https://www.numerama.com/pop-culture/feed/",
    "business": "https://www.numerama.com/business/feed/",
    "politique":"https://www.numerama.com/politique/feed/",
    "all":      "https://www.numerama.com/feed/",   # flux général
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
    "Accept-Language": "fr-FR,fr;q=0.9",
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


def make_unique_slug(base_slug: str) -> str:
    slug = base_slug[:240]
    n = 1
    while Article.objects.filter(slug=slug).exists():
        slug = f"{base_slug[:235]}-{n}"
        n += 1
    return slug


def parse_rss_numerama(rss_url: str, since: datetime) -> list:
    """
    Récupère TOUS les articles du flux RSS publiés depuis `since`.
    Pas de limite artificielle — on prend tout ce qui est dans la fenêtre.
    """
    try:
        resp = requests.get(rss_url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("RSS inaccessible %s : %s", rss_url, exc)
        return []

    soup  = BeautifulSoup(resp.content, "xml")
    items = soup.find_all("item")
    results = []

    for item in items:
        title = item.find("title")
        link  = item.find("link")
        desc  = item.find("description")
        pub   = item.find("pubDate")
        encl  = item.find("enclosure")
        media = item.find("media:content")

        if not title or not link:
            continue

        # ── Date de publication ──────────────────────────────────────────
        pub_date = None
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

        if pub_date is None:
            pub_date = datetime.now()

        # ── Filtre par date ──────────────────────────────────────────────
        if pub_date < since:
            continue   # article trop ancien, on arrête pas (le RSS n'est pas tjrs trié)

        # ── Image depuis le RSS ──────────────────────────────────────────
        image_url = ""
        if encl and encl.get("type", "").startswith("image"):
            image_url = encl.get("url", "")
        elif media and media.get("url"):
            image_url = media.get("url", "")
        elif desc:
            d_soup = BeautifulSoup(desc.text, "html.parser")
            img = d_soup.find("img")
            if img:
                image_url = img.get("src", "")

        results.append({
            "title":          title.text.strip(),
            "url":            link.text.strip(),
            "published_date": pub_date,
            "excerpt":        BeautifulSoup(desc.text, "html.parser").get_text()[:300] if desc else "",
            "image_url":      image_url,
        })

    results.sort(key=lambda x: x["published_date"], reverse=True)
    return results

def fetch_numerama_content(url: str) -> tuple:
    """
    Extrait le contenu d'un article Numerama (WordPress).
    Retourne (content_html, image_url).
    """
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
        


def clean_content(content: str) -> str:
    """Retire les blocs promotionnels sans couper le contenu qui suit."""

    remove_only = [
        "Recevez tous les soirs un résumé de l\u2019actu importante avec Le Récap\u2019",
        "Recevez tous les soirs un résumé de l'actu importante avec Le Récap'",
        "Crédit photo de la une",
    ]
    cut_after = [
        "Zéro publicité, fonctions avancées",
        "Découvrez les nombreux avantages de Numerama+",
        "Vous avez lu 0 articles sur Numerama",
        "Tout le monde n'a pas les moyens de payer",
        "voici trois bonnes raisons de soutenir",
        "Ajoutez Numerama à votre écran d'accueil",
        "Pour ne rien manquer de l'actualité, suivez Numerama",
        "Bénéficiez de nombreux avantages en devenant",
    ]

    for phrase in remove_only:
        content = content.replace(phrase, "")

    for phrase in cut_after:
        if phrase in content:
            content = content[:content.index(phrase)]

    # Dédoublonnage des <p>
    soup = BeautifulSoup(content, "html.parser")
    seen = set()
    for tag in soup.find_all("p"):
        text = tag.get_text(strip=True)
        if text in seen or not text:
            tag.decompose()
        else:
            seen.add(text)

    return str(soup).strip()


# ════════════════════════════════════════════════════════════════════════════
#  Commande Django
# ════════════════════════════════════════════════════════════════════════════

class Command(BaseCommand):
    help = "Rattrapage Numerama : importe tous les articles des N derniers jours."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=3,
            help="Nombre de jours à remonter (défaut : 3).",
        )
        parser.add_argument(
            "--section",
            type=str,
            default="all",
            choices=list(NUMERAMA_SECTIONS.keys()),
            help="Section Numerama à scraper (défaut : all).",
        )
        parser.add_argument(
            "--publish",
            action="store_true",
            help="Publier directement (défaut : brouillon).",
        )

    def handle(self, *args, **options):
        days    = options["days"]
        section = options["section"]
        publish = options["publish"]
        status  = "published" if publish else "draft"

        since   = datetime.now() - timedelta(days=days)
        rss_url = NUMERAMA_SECTIONS[section]

        self.stdout.write(
            f"\n📡 Numerama — section « {section} » "
            f"| fenêtre : {days} jour(s) depuis {since.strftime('%d/%m/%Y %H:%M')}\n"
        )

        items = parse_rss_numerama(rss_url, since=since)
        self.stdout.write(f"  → {len(items)} article(s) trouvé(s) dans le RSS\n")

        if not items:
            self.stdout.write(self.style.WARNING("Aucun article dans la fenêtre."))
            return

        bot      = get_bot_user()
        category = get_or_create_category("Technologie")
        created  = 0
        skipped  = 0

        for item in items:
            title = item["title"][:249]
            url   = item["url"]

            # ── Doublon ──────────────────────────────────────────────────
            if Article.objects.filter(content__icontains=url).exists():
                self.stdout.write(f"  ⏭  Déjà importé : {title[:70]}")
                skipped += 1
                continue

            # ── Contenu ──────────────────────────────────────────────────
            content, image_url = fetch_numerama_content(url)
            content = clean_content(content)

            if not image_url:
                image_url = item.get("image_url", "")

            if not content:
                self.stdout.write(f"  ⚠️  Contenu vide   : {title[:70]}")
                continue

            # ── Mention source ────────────────────────────────────────────
            source_mention = (
                f"\n\n---\n"
                f"*Source : [Numerama]({url})*\n"
                f"*Importé automatiquement le {datetime.now().strftime('%d/%m/%Y')}*"
            )

            Article.objects.create(
                title        = title,
                slug         = make_unique_slug(slugify(title)),
                excerpt      = item["excerpt"],
                content      = content + source_mention,
                author       = bot,
                category     = category,
                status       = status,
                published_at = item["published_date"] if publish else None,
                cover_image_url = image_url,
            )

            img_info = " 🖼️" if image_url else ""
            self.stdout.write(f"  ✅{img_info} {title[:70]}")
            created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"\n🎉 Terminé — {created} créé(s), {skipped} ignoré(s) (doublons)."
            )
        )