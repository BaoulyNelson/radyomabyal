# noyau/context_processors.py
from .models import StationSettings
from applications.actualites.models import Categorie
from datetime import datetime


def parametres_station(request):
    try:
        configuration = StationSettings.obtenir_configuration()
    except Exception:
        configuration = None

    emission_en_cours = None
    try:
        from applications.emissions.models import CreneauHoraire

        maintenant = datetime.now()
        bloc = (
            CreneauHoraire.objects.filter(
                actif=True,
                jour_semaine=maintenant.weekday(),
                heure_debut__lte=maintenant.time(),
                heure_fin__gte=maintenant.time(),
            )
            .select_related("emission")
            .first()
        )

        if bloc:
            emission_en_cours = bloc.emission
    except Exception:
        pass

    return {
        "parametres_station": configuration,
        "configuration_site": configuration,
        "categories_navigation": Categorie.objects.order_by("ordre", "nom"),
        "emission_en_cours": emission_en_cours,
    }
