from django.views.generic import TemplateView
from django.shortcuts import render
from applications.noyau.models import Animateur, Parrain
from applications.emissions.models import Emission
from applications.podcasts.models import EpisodePodcast
from applications.direct.models import StatutAntenne
import uuid
import logging
from moncashify import API
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from .models import Don
from datetime import datetime
from zoneinfo import ZoneInfo
from applications.emissions.models import CreneauHoraire

logger = logging.getLogger(__name__)


def _prochain_creneau(now=None):
    now = now or datetime.now(ZoneInfo(settings.TIME_ZONE))
    candidats = []

    creneaux = CreneauHoraire.objects.filter(
        actif=True, emission__actif=True
    ).select_related("emission")
    for creneau in creneaux:
        jours_restants = (creneau.jour_semaine - now.weekday()) % 7
        if jours_restants == 0 and creneau.heure_debut <= now.time():
            jours_restants = 7
        candidats.append((jours_restants, creneau.heure_debut, creneau))

    if not candidats:
        return None, None

    jours_restants, _, creneau = min(candidats, key=lambda item: item[:2])
    return creneau, jours_restants


class AccueilVue(TemplateView):
    template_name = "noyau/accueil.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["emissions_a_la_une"] = Emission.objects.filter(
            mise_en_avant=True, actif=True
        )[:6]
        context["statut_antenne_actuel"] = StatutAntenne.obtenir_actuel()
        context["derniers_episodes"] = (
            EpisodePodcast.objects.select_related("emission")
            .filter(est_publie=True)
            .order_by("-publie_le")[:6]
        )
        context["parrains"] = Parrain.objects.order_by(
            "-type_parrainage", "-date_creation"
        )[:6]
        context["animateurs_a_la_une"] = Animateur.objects.filter(mise_en_avant=True)[
            :4
        ]
        prochaine_emission, jours_restants = _prochain_creneau()
        context["prochaine_emission"] = prochaine_emission
        context["prochaine_emission_jours"] = jours_restants
        if prochaine_emission:
            if jours_restants == 0:
                context["prochaine_emission_jour"] = "Aujourd'hui"
            elif jours_restants == 1:
                context["prochaine_emission_jour"] = "Demain"
            else:
                context["prochaine_emission_jour"] = (
                    prochaine_emission.get_jour_semaine_display()
                )

        try:
            context["statut_antenne"] = StatutAntenne.obtenir_actuel()
        except Exception:
            context["statut_antenne"] = None

        return context


class AProposVue(TemplateView):
    template_name = "noyau/a_propos.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["animateurs"] = Animateur.objects.all()
        context["parrains"] = Parrain.objects.order_by(
            "-type_parrainage", "-date_creation"
        )
        return context


class ConfidentialiteVue(TemplateView):
    template_name = "noyau/confidentialite.html"


class ConditionsVue(TemplateView):
    template_name = "noyau/conditions.html"


class AnimateursVedettesVue(TemplateView):
    template_name = "noyau/animateurs_a_la_une.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["animateurs"] = Animateur.objects.filter(mise_en_avant=True)
        return context


__all__ = [
    "AccueilVue",
    "AProposVue",
    "ConfidentialiteVue",
    "ConditionsVue",
    "AnimateursVedettesVue",
    "faire_don",
    "traiter_don",
    "soumettre_don",
    "don_merci",
]


logger = logging.getLogger(__name__)

informations_bancaires = {
    "sogebank_gds": {
        "bank_label": "Nom de la banque",
        "bank_name": "Sogebank (HTG)",
        "account_holder": "Remy Jean-Baptiste",
        "address": "Jacmel",
        "phone": "50937436326",
        "account_label": "Numéro de compte",
        "account_number": "210-129-05-97",
        "devise": "HTG",
        "taux": 136,
        "instruction": "Envoyez le montant total aux coordonnées ci-dessous.",
        "preuve_label": "Preuve de dépôt",
        "sender_label": "Nom du titulaire du compte",
    },
    "sogebank_us": {
        "bank_label": "Nom de la banque",
        "bank_name": "Sogebank (USD)",
        "account_holder": "Remy Jean-Baptiste",
        "address": "Jacmel",
        "phone": "50937436326",
        "account_label": "Numéro de compte",
        "account_number": "211-1151-565",
        "devise": "USD",
        "taux": 1,
        "instruction": "Envoyez le montant total aux coordonnées ci-dessous.",
        "preuve_label": "Preuve de dépôt",
        "sender_label": "Nom du titulaire du compte",
    },
    "unibank_us": {
        "bank_label": "Nom de la banque",
        "bank_name": "Unibank USD",
        "account_holder": "Remy Jean-Baptiste",
        "address": "Jacmel",
        "phone": "50937436326",
        "account_label": "Numéro de compte",
        "account_number": "000-2316-2648-5345",
        "devise": "USD",
        "taux": 1.03,
        "instruction": "Envoyez ce montant aux coordonnées ci-dessous.",
        "preuve_label": "Preuve de dépôt",
        "sender_label": "Nom du titulaire du compte",
    },
    "zelle": {
        "bank_label": "Nom de la banque",
        "bank_name": "ZELLE",
        "account_holder": "Radyomabyal FM",
        "address": "Marbial",
        "phone": None,
        "account_label": "Compte",
        "account_number": "aschedom@gmail.com",
        "devise": "USD",
        "taux": 1.02,
        "instruction": "Envoyez le montant total aux coordonnées ci-dessous.",
        "preuve_label": "Preuve de dépôt",
        "sender_label": "Nom de l'expéditeur",
    },
}

# Alias de compatibilité pour l’ancien nom de configuration bancaire.
BANK_INFO = informations_bancaires


def faire_don(request):
    return render(
        request,
        "noyau/faire_don.html",
        {
            "paypal_email": settings.PAYPAL_EMAIL,
        },
    )


def traiter_don(request):
    if request.method != "POST":
        return redirect("noyau:faire_don")

    methode = request.POST.get("methode")
    montant_raw = request.POST.get("montant")

    try:
        montant = float(montant_raw)
        if montant < 1:
            raise ValueError()
    except (ValueError, TypeError):
        messages.error(request, "Montant invalide. Minimum 1 $.")
        return redirect("noyau:faire_don")

    if methode == "moncash":
        try:
            moncash_api = API(
                client_id=settings.MONCASH_CLIENT_ID,
                secret_key=settings.MONCASH_SECRET_ID,
                debug=settings.MONCASH_DEBUG,
            )
            order_id = f"don-{uuid.uuid4().hex[:12]}"
            montant_htg = round(montant * 136, 2)
            payment = moncash_api.payment(order_id=order_id, amount=montant_htg)
            payment_url = getattr(payment, "redirect_url", None) or getattr(
                payment, "payment_url", None
            )
            if payment_url:
                return redirect(payment_url)
            messages.error(request, "Impossible de récupérer l'URL MonCash.")
        except Exception as e:
            logger.error(f"Erreur don MonCash : {e}", exc_info=True)
            messages.error(
                request, "MonCash est indisponible. Veuillez réessayer plus tard."
            )
        return redirect("noyau:faire_don")

    elif methode == "paypal":
        paypal_url = (
            f"https://www.paypal.com/cgi-bin/webscr"
            f"?cmd=_donations"
            f"&business={settings.PAYPAL_EMAIL}"
            f"&amount={montant}"
            f"&currency_code=USD"
            f"&item_name=Don+Media"
            f"&return={settings.SITE_URL}/faire-un-don/merci/"
            f"&cancel_return={settings.SITE_URL}/faire-un-don/"
        )
        return redirect(paypal_url)

    elif methode in BANK_INFO:
        info = BANK_INFO[methode]
        montant_local = round(montant * info["taux"], 2)
        return render(
            request,
            "noyau/confirmer_don.html",
            {
                "methode": methode,
                "montant": f"{montant:.2f}",
                "montant_local": f"{montant_local:.2f}",
                "devise": info["devise"],
                "instruction": info["instruction"],
                "bank_label": info["bank_label"],
                "bank_name": info["bank_name"],
                "account_holder": info["account_holder"],
                "address": info["address"],
                "phone": info["phone"],
                "account_label": info["account_label"],
                "account_number": info["account_number"],
                "preuve_label": info["preuve_label"],
                "sender_label": info["sender_label"],
            },
        )

    messages.error(request, "Méthode de paiement non reconnue.")
    return redirect("noyau:faire_don")


def soumettre_don(request):
    if request.method != "POST":
        return redirect("noyau:faire_don")

    methode = request.POST.get("methode", "").strip()
    montant_raw = request.POST.get("montant", "").strip()
    nom_envoyeur = request.POST.get("nom_envoyeur", "").strip()
    preuve = request.FILES.get("preuve")

    # Validation des champs
    if not methode or not nom_envoyeur or not preuve:
        messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        return redirect("noyau:faire_don")

    try:
        montant = float(montant_raw)
        if montant < 1:
            raise ValueError()
    except (ValueError, TypeError):
        messages.error(request, "Montant invalide.")
        return redirect("noyau:faire_don")

    # Validation du type de fichier
    types_autorises = ["image/jpeg", "image/png"]
    if preuve.content_type not in types_autorises:
        messages.error(request, "Format de fichier non accepté. Utilisez JPG ou PNG.")
        return redirect("noyau:faire_don")

    # Sauvegarde en base de données
    try:
        don = Don.objects.create(
            methode=methode,
            montant=montant,
            nom_envoyeur=nom_envoyeur,
            preuve=preuve,
            statut="en_attente",
        )
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde du don : {e}", exc_info=True)
        messages.error(request, "Une erreur est survenue. Veuillez réessayer.")
        return redirect("noyau:faire_don")

    # Notification par email à l'administrateur
    try:
        sujet = f"Nouveau don en attente — {nom_envoyeur} ({montant} USD)"
        corps = (
            f"Un nouveau don a été soumis et attend votre validation.\n\n"
            f"Expéditeur  : {nom_envoyeur}\n"
            f"Montant     : {montant} USD\n"
            f"Méthode     : {methode}\n"
            f"Date        : {don.date_soumis.strftime('%d/%m/%Y à %H:%M')}\n\n"
            f"Connectez-vous au panneau d'administration pour valider ou rejeter ce don :\n"
            f"{settings.SITE_URL}/admin/noyau/don/{don.pk}/change/"
        )
        email = EmailMessage(
            subject=sujet,
            body=corps,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.ADMIN_EMAIL],
        )
        # Joindre la preuve
        don.preuve.open()
        email.attach(don.preuve.name, don.preuve.read(), preuve.content_type)
        don.preuve.close()
        email.send(fail_silently=False)

    except Exception as e:
        # L'email échoue mais le don est déjà sauvegardé — on log sans bloquer
        logger.error(
            f"Échec de l'envoi de la notification email (don #{don.pk}) : {e}",
            exc_info=True,
        )

    logger.info(f"Don #{don.pk} soumis — {methode} {montant} USD par {nom_envoyeur}")
    return redirect("noyau:don_merci")


def don_merci(request):
    return render(request, "noyau/merci_don.html")
