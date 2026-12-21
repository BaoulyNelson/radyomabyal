from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid


def chemin_photo_profil(instance, filename):
    ext = filename.rsplit(".", 1)[-1]
    return f"avatars/{uuid.uuid4().hex}.{ext}"


class ProfilUtilisateur(models.Model):
    ROLE_CHOICES = [
        ("reader", "Lecteur"),
        ("journalist", "Journaliste"),
        ("content_editor", "Éditeur de contenu"),
        ("station_manager", "Gestionnaire de station"),
        ("admin", "Administrateur"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    photo_profil = models.ImageField(
        "Photo de profil", upload_to=chemin_photo_profil, blank=True, null=True
    )
    photo_google_url = models.URLField(
        "URL de la photo Google", max_length=1000, blank=True
    )
    biographie = models.TextField("Biographie", max_length=500, blank=True)
    telephone = models.CharField("Téléphone", max_length=50, blank=True)
    role_utilisateur = models.CharField(
        "Rôle", max_length=20, choices=ROLE_CHOICES, default="reader"
    )
    site_web = models.URLField("Site web", blank=True)
    compte_twitter = models.CharField(
        "Twitter / X", max_length=50, blank=True, help_text="@pseudo uniquement"
    )
    abonnement_infolettre = models.BooleanField("Abonné à l’infolettre", default=True)
    notifications_courriel = models.BooleanField(
        "Notifications par e-mail", default=True
    )
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.afficher_role()}"

    # ── Helpers Radyo Mabyal FM ───────────────────────────────────────────────────
    def get_initials(self):
        fn, ln = self.user.first_name, self.user.last_name
        if fn and ln:
            return f"{fn[0]}{ln[0]}".upper()
        return self.user.username[:2].upper()

    def get_role_display_color(self):
        return {
            "reader": "#6B7280",
            "journalist": "#2a9d8f",
            "content_editor": "#f4a261",
            "station_manager": "#E63946",
            "admin": "#0D0D0D",
        }.get(self.role_utilisateur, "#6B7280")

    def get_avatar_url(self):
        if self.photo_profil:
            return self.photo_profil.url
        return self.photo_google_url or None

    def set_google_photo_url(self, photo_url):
        if photo_url:
            self.photo_google_url = photo_url
            self.save(update_fields=["photo_google_url", "modifie_le"])

    # ── Helpers Radio (dashboard) ─────────────────────────────────────────────
    @property
    def is_station_manager(self):
        return self.role_utilisateur == "station_manager"

    @property
    def is_content_editor(self):
        return self.role_utilisateur in ("content_editor", "station_manager")

    @property
    def is_journalist(self):
        return self.role_utilisateur == "journalist"

    @property
    def has_dashboard_access(self):
        return self.role_utilisateur in (
            "journalist",
            "content_editor",
            "station_manager",
            "admin",
        )

    def afficher_role(self):
        return self.get_role_utilisateur_display()

    @property
    def badge_role(self):
        return self.afficher_role().upper()


# ── DashboardLog (depuis le projet radio) ─────────────────────────────────────
class JournalTableauBord(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField("Action", max_length=200)
    nom_modele = models.CharField("Modèle", max_length=100, blank=True)
    identifiant_objet = models.IntegerField("ID objet", blank=True, null=True)
    details = models.TextField("Détails", blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Log dashboard"
        verbose_name_plural = "Logs dashboard"
        ordering = ["-cree_le"]

    def __str__(self):
        return f"{self.utilisateur.username} — {self.action} — {self.cree_le.strftime('%d/%m/%Y %H:%M')}"


# ── Signaux ───────────────────────────────────────────────────────────────────
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        ProfilUtilisateur.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except ProfilUtilisateur.DoesNotExist:
        ProfilUtilisateur.objects.create(user=instance)
