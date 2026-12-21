from django.contrib import admin
from django.utils.html import format_html
from .models import ProfilUtilisateur

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import ProfilUtilisateur
from django.contrib.auth.models import Group

# ── Actions groupées ─────────────────────────────────────────────────────────


def make_role_action(role, label):
    def action(modeladmin, request, queryset):
        # Met à jour (ou crée) le profil de chaque utilisateur sélectionné
        for user in queryset:
            ProfilUtilisateur.objects.update_or_create(
                user=user, defaults={"role_utilisateur": role}
            )
        modeladmin.message_user(
            request, f"{queryset.count()} utilisateur(s) passé(s) en « {label} »."
        )

    action.short_description = f"Attribuer le rôle : {label}"
    action.__name__ = f"set_role_{role}"  # nom unique obligatoire
    return action


assign_reader = make_role_action("reader", "Lecteur")
assign_journalist = make_role_action("journalist", "Journaliste")
assign_editor = make_role_action("editor", "Éditeur")
assign_admin = make_role_action("admin", "Administrateur")


def make_add_to_group_action(group_name):
    def action(modeladmin, request, queryset):
        try:
            group = Group.objects.get(name=group_name)
            for user in queryset:
                user.groups.add(group)
            modeladmin.message_user(
                request,
                f"{queryset.count()} utilisateur(s) ajouté(s) au groupe « {group_name} ».",
            )
        except Group.DoesNotExist:
            modeladmin.message_user(
                request, f"Groupe « {group_name} » introuvable.", level="error"
            )

    action.short_description = f"Ajouter au groupe : {group_name}"
    action.__name__ = f"add_to_group_{group_name.lower().replace(' ', '_')}"
    return action


class CustomUserAdmin(UserAdmin):
    actions = [
        *UserAdmin.actions,
        assign_reader,
        assign_journalist,
        assign_editor,
        assign_admin,
        make_add_to_group_action("Éditeurs"),
        make_add_to_group_action("Journalistes"),
        make_add_to_group_action("Modérateurs"),
    ]

    list_display = (*UserAdmin.list_display, "profile_role")

    def profile_role(self, obj):
        try:
            profile = obj.profile
        except ProfilUtilisateur.DoesNotExist:
            return "—"
        colors = {
            "reader": "#6B7280",
            "journalist": "#2a9d8f",
            "editor": "#E63946",
            "admin": "#0D0D0D",
        }
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;'
            'border-radius:4px;font-size:11px">{}</span>',
            colors.get(profile.role_utilisateur, "#ccc"),
            profile.afficher_role(),
        )

    profile_role.short_description = "Rôle"


# Ré-enregistre User avec le nouvel admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(ProfilUtilisateur)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        "avatar_preview",
        "full_name",
        "role_badge",
        "abonnement_infolettre",
        "cree_le",
    )
    list_filter = (
        "role_utilisateur",
        "abonnement_infolettre",
        "notifications_courriel",
    )
    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
    )
    readonly_fields = ("cree_le", "modifie_le")

    fieldsets = (
        (
            "👤 Identité",
            {"fields": ("user", "photo_profil", "biographie", "role_utilisateur")},
        ),
        ("🔗 Réseaux", {"fields": ("site_web", "compte_twitter")}),
        (
            "⚙️ Préférences",
            {"fields": ("abonnement_infolettre", "notifications_courriel")},
        ),
        (
            "📅 Dates",
            {"fields": ("cree_le", "modifie_le"), "classes": ("collapse",)},
        ),
    )

    def full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    full_name.short_description = "Utilisateur"

    def avatar_preview(self, obj):
        avatar_url = obj.get_avatar_url()
        if avatar_url:
            return format_html(
                '<img src="{}" style="width:32px;height:32px;border-radius:50%;object-fit:cover">',
                avatar_url,
            )
        initials = obj.get_initials()
        color = obj.get_role_display_color()
        return format_html(
            '<div style="width:32px;height:32px;border-radius:50%;background:{};'
            "display:flex;align-items:center;justify-content:center;"
            'color:#fff;font-weight:700;font-size:11px">{}</div>',
            color,
            initials,
        )

    avatar_preview.short_description = ""

    def role_badge(self, obj):
        colors = {
            "reader": "#6B7280",
            "journalist": "#2a9d8f",
            "editor": "#E63946",
            "admin": "#0D0D0D",
        }
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;'
            'border-radius:4px;font-size:11px">{}</span>',
            colors.get(obj.role_utilisateur, "#ccc"),
            obj.afficher_role(),
        )

    role_badge.short_description = "Rôle"
