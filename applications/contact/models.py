from django.db import models


class MessageContact(models.Model):
    """Stocke les messages envoyés depuis le formulaire de contact."""

    nom = models.CharField(max_length=200, verbose_name="Nom")
    courriel = models.EmailField(verbose_name="Adresse e-mail")
    sujet = models.CharField(max_length=200, blank=True, verbose_name="Sujet")
    contenu = models.TextField(verbose_name="Message")
    est_lu = models.BooleanField(default=False, verbose_name="Lu")
    cree_le = models.DateTimeField(auto_now_add=True, verbose_name="Date d'envoi")

    class Meta:
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.nom} - {self.cree_le.strftime('%d/%m/%Y %H:%M')}"
