from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import CreneauHoraire, Emission, RappelEmission


class ListeEmissionsView(ListView):
    model = Emission
    template_name = "emissions/liste.html"
    context_object_name = "emissions"
    paginate_by = 12

    def get_queryset(self):
        return Emission.objects.filter(actif=True).order_by("ordre", "titre")


class DetailEmissionView(DetailView):
    model = Emission
    template_name = "emissions/detail.html"
    context_object_name = "emission"
    slug_field = "identifiant"
    slug_url_kwarg = "identifiant"

    def get_queryset(self):
        return Emission.objects.filter(actif=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["creneaux"] = self.object.obtenir_creneaux()
        context["derniers_episodes"] = self.object.obtenir_derniers_episodes(nombre=10)
        context["rappel_actif"] = (
            self.request.user.is_authenticated
            and RappelEmission.objects.filter(
                utilisateur=self.request.user,
                emission=self.object,
                actif=True,
            ).exists()
        )
        return context


@login_required(login_url="comptes:login")
@require_POST
def basculer_rappel_emission(request, identifiant):
    emission = get_object_or_404(Emission, identifiant=identifiant, actif=True)
    if not request.user.email:
        messages.error(
            request,
            "Ajoutez une adresse e-mail à votre compte pour recevoir un rappel.",
        )
        return redirect(emission.obtenir_url_absolue())

    rappel, cree = RappelEmission.objects.get_or_create(
        utilisateur=request.user,
        emission=emission,
    )
    if cree or not rappel.actif:
        rappel.actif = True
        rappel.save(update_fields=["actif"])
        messages.success(
            request, "Rappel activé : vous recevrez un e-mail 15 minutes avant."
        )
    else:
        rappel.actif = False
        rappel.save(update_fields=["actif"])
        messages.info(request, "Rappel désactivé.")

    return redirect(emission.obtenir_url_absolue())


def afficher_grille(request):
    """Afficher la grille hebdomadaire."""

    # Get all schedule blocks grouped by day
    schedule_data = {}
    for day_num in range(7):
        nom_jour = dict(CreneauHoraire.JOURS_SEMAINE)[day_num]
        creneaux = (
            CreneauHoraire.objects.filter(jour_semaine=day_num, actif=True)
            .select_related("emission")
            .order_by("heure_debut")
        )
        schedule_data[nom_jour] = creneaux

    context = {
        "grille": schedule_data,
        "jours_semaine": [jour[1] for jour in CreneauHoraire.JOURS_SEMAINE],
    }

    return render(request, "emissions/grille.html", context)
