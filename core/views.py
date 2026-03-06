from django.views.generic import TemplateView
from django.shortcuts import render
from core.models import Animateur, Parrain
from shows.models import Show
from podcasts.models import Episode
from live.models import OnAirStatus
import uuid
import logging
from moncashify import API
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from .models import Don



logger = logging.getLogger(__name__)

class HomeView(TemplateView):
    template_name = 'core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Featured shows
        context['featured_shows'] = Show.objects.filter(is_featured=True, is_active=True)[:6]
        # Get current on-air status
        context['current_status']= OnAirStatus.get_current()
        # Latest episodes
        context['latest_episodes'] = Episode.objects.select_related('show').filter(
            is_published=True
        ).order_by('-published_date')[:6]
        
        # Get sponsors/parrains
        context['parrains'] = Parrain.objects.order_by('-type_parrainage', '-date_creation')[:6]
        

        
        context['featured_animateurs'] = Animateur.objects.filter(is_featured=True)[:4]

        # Current on-air status
        try:
            context['on_air_status'] = OnAirStatus.get_current()
        except:
            context['on_air_status'] = None
        
        return context




class AboutView(TemplateView):
    template_name = 'core/about.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get all animateurs for about page
        context['animateurs'] = Animateur.objects.all()
        
        # Get all parrains for about page
        context['parrains'] = Parrain.objects.order_by('-type_parrainage', '-date_creation')
        
        return context



class PrivacyView(TemplateView):
    template_name = 'core/privacy.html'


class TermsView(TemplateView):
    template_name = 'core/terms.html'
    
    
class FeaturedAnimateursListView(TemplateView):
    template_name = 'core/featured_list.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['animateurs'] = Animateur.objects.filter(is_featured=True)
        
        return context
    

logger = logging.getLogger(__name__)

BANK_INFO = {
    'sogebank_gds': {
        'bank_label':     'Nom de la banque',
        'bank_name':      'Sogebank (HTG)',
        'account_holder': 'Remy Jean-Baptiste',
        'address':        'Jacmel',
        'phone':          '50937436326',
        'account_label':  'Numéro de compte',
        'account_number': '210-129-05-97',
        'devise':         'HTG',
        'taux':           136,
        'instruction':    'Envoyez le montant total aux coordonnées ci-dessous.',
        'preuve_label':   'Preuve de dépôt',
        'sender_label':   'Nom du titulaire du compte',
    },
    'sogebank_us': {
        'bank_label':     'Nom de la banque',
        'bank_name':      'Sogebank (USD)',
        'account_holder': 'Remy Jean-Baptiste',
        'address':        'Jacmel',
        'phone':          '50937436326',
        'account_label':  'Numéro de compte',
        'account_number': '211-1151-565',
        'devise':         'USD',
        'taux':           1,
        'instruction':    'Envoyez le montant total aux coordonnées ci-dessous.',
        'preuve_label':   'Preuve de dépôt',
        'sender_label':   'Nom du titulaire du compte',
    },
    'unibank_us': {
        'bank_label':     'Nom de la banque',
        'bank_name':      'Unibank USD',
        'account_holder': 'Remy Jean-Baptiste',
        'address':        'Jacmel',
        'phone':          '50937436326',
        'account_label':  'Numéro de compte',
        'account_number': '000-2316-2648-5345',
        'devise':         'USD',
        'taux':           1.03,
        'instruction':    'Envoyez ce montant aux coordonnées ci-dessous.',
        'preuve_label':   'Preuve de dépôt',
        'sender_label':   'Nom du titulaire du compte',
    },
    'zelle': {
        'bank_label':     'Nom de la banque',
        'bank_name':      'ZELLE',
        'account_holder': 'Radyomabyal FM',
        'address':        'Marbial',
        'phone':          None,
        'account_label':  'Compte',
        'account_number': 'aschedom@gmail.com',
        'devise':         'USD',
        'taux':           1.02,
        'instruction':    'Envoyez le montant total aux coordonnées ci-dessous.',
        'preuve_label':   'Preuve de dépôt',
        'sender_label':   'Nom de l\'expéditeur',
    },
}

@login_required
def faire_don(request):
    return render(request, 'core/faire_don.html', {
        'paypal_email': settings.PAYPAL_EMAIL,
    })


def traiter_don(request):
    if request.method != 'POST':
        return redirect('core:faire_don')

    methode     = request.POST.get('methode')
    montant_raw = request.POST.get('montant')

    try:
        montant = float(montant_raw)
        if montant < 1:
            raise ValueError()
    except (ValueError, TypeError):
        messages.error(request, "Montant invalide. Minimum 1 $.")
        return redirect('core:faire_don')

    if methode == 'moncash':
        try:
            moncash_api = API(
                client_id=settings.MONCASH_CLIENT_ID,
                secret_key=settings.MONCASH_SECRET_ID,
                debug=settings.MONCASH_DEBUG
            )
            order_id    = f"don-{uuid.uuid4().hex[:12]}"
            montant_htg = round(montant * 136, 2)
            payment = moncash_api.payment(order_id=order_id, amount=montant_htg)
            payment_url = getattr(payment, 'redirect_url', None) or getattr(payment, 'payment_url', None)
            if payment_url:
                return redirect(payment_url)
            messages.error(request, "Impossible de récupérer l'URL MonCash.")
        except Exception as e:
            logger.error(f"Erreur don MonCash : {e}", exc_info=True)
            messages.error(request, "MonCash est indisponible. Veuillez réessayer plus tard.")
        return redirect('core:faire_don')

    elif methode == 'paypal':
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
        montant_local = round(montant * info['taux'], 2)
        return render(request, 'core/confirm_don.html', {
            'methode':        methode,
            'montant':        f"{montant:.2f}",
            'montant_local':  f"{montant_local:.2f}",
            'devise':         info['devise'],
            'instruction':    info['instruction'],
            'bank_label':     info['bank_label'],
            'bank_name':      info['bank_name'],
            'account_holder': info['account_holder'],
            'address':        info['address'],
            'phone':          info['phone'],
            'account_label':  info['account_label'],
            'account_number': info['account_number'],
            'preuve_label':   info['preuve_label'],
            'sender_label':   info['sender_label'],
        })

    messages.error(request, "Méthode de paiement non reconnue.")
    return redirect('core:faire_don')




def soumettre_don(request):
    if request.method != 'POST':
        return redirect('core:faire_don')

    methode      = request.POST.get('methode', '').strip()
    montant_raw  = request.POST.get('montant', '').strip()
    nom_envoyeur = request.POST.get('nom_envoyeur', '').strip()
    preuve       = request.FILES.get('preuve')

    # Validation des champs
    if not methode or not nom_envoyeur or not preuve:
        messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        return redirect('core:faire_don')

    try:
        montant = float(montant_raw)
        if montant < 1:
            raise ValueError()
    except (ValueError, TypeError):
        messages.error(request, "Montant invalide.")
        return redirect('core:faire_don')

    # Validation du type de fichier
    types_autorises = ['image/jpeg', 'image/png']
    if preuve.content_type not in types_autorises:
        messages.error(request, "Format de fichier non accepté. Utilisez JPG ou PNG.")
        return redirect('core:faire_don')

    # Sauvegarde en base de données
    try:
        don = Don.objects.create(
            methode=methode,
            montant=montant,
            nom_envoyeur=nom_envoyeur,
            preuve=preuve,
            statut='en_attente',
        )
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde du don : {e}", exc_info=True)
        messages.error(request, "Une erreur est survenue. Veuillez réessayer.")
        return redirect('core:faire_don')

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
            f"{settings.SITE_URL}/admin/core/don/{don.pk}/change/"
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
        logger.error(f"Échec de l'envoi de la notification email (don #{don.pk}) : {e}", exc_info=True)

    logger.info(f"Don #{don.pk} soumis — {methode} {montant} USD par {nom_envoyeur}")
    return redirect('core:don_merci')


def don_merci(request):
    return render(request, 'core/don_merci.html')