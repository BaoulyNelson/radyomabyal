from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class StatutAntenne(models.Model):
    """
    Singleton model to track current on-air status.
    Can reference a Show or use custom message.
    """

    emission_actuelle = models.ForeignKey(
        "shows.Emission",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Émission en cours",
    )
    message_personnalise = models.CharField(
        max_length=200,
        blank=True,
        help_text="Message personnalisé (remplace le titre de l'émission si renseigné)",
        verbose_name="Message personnalisé",
    )
    est_en_direct = models.BooleanField(
        default=True,
        help_text="Cocher si la station diffuse en direct",
        verbose_name="Diffusion en direct",
    )
    modifie_le = models.DateTimeField(auto_now=True)
    mode_automatique = models.BooleanField(
        default=True,
        help_text="Déterminer automatiquement selon la programmation",
        verbose_name="Automatique",
    )

    class Meta:
        verbose_name = "Statut antenne"
        verbose_name_plural = "Statut antenne"

    def clean(self):
        """Ensure only one instance exists"""
        if not self.pk and StatutAntenne.objects.exists():
            raise ValidationError("Il ne peut y avoir qu'un seul statut antenne.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.message_personnalise:
            return self.message_personnalise
        elif self.emission_actuelle:
            return f"En antenne: {self.emission_actuelle.titre}"
        return "Statut antenne"

    # @classmethod
    # def get_current(cls):
    #     try:
    #         return cls.objects.get(pk=1)
    #     except cls.DoesNotExist:
    #         # Crée sans passer par save() pour contourner le clean()
    #         return cls.objects.create(pk=1, is_live=False)

    @classmethod
    def obtenir_actuel(cls):
        try:
            status = cls.objects.get(pk=1)
        except cls.DoesNotExist:
            status = cls.objects.create(pk=1, est_en_direct=False)

        # Si mode automatique, détermine l'émission selon la programmation
        if status.mode_automatique:
            from datetime import datetime
            from applications.emissions.models import CreneauHoraire

            now = datetime.now()
            block = (
                CreneauHoraire.objects.filter(
                    actif=True,
                    jour_semaine=now.weekday(),
                    heure_debut__lte=now.time(),
                    heure_fin__gte=now.time(),
                )
                .select_related("emission")
                .first()
            )

            if block:
                # Créneau trouvé → on remplace
                status.est_en_direct = True
                status.emission_actuelle = block.emission
            # Sinon → on garde les valeurs manuelles de l'admin

        return status

    def obtenir_message_affiche(self):
        """Get the message to display"""
        if self.message_personnalise:
            return self.message_personnalise
        elif self.emission_actuelle:
            return self.emission_actuelle.titre
        return "Musique non-stop"
