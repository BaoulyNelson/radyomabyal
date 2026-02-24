from django.contrib import admin
from django.utils.html import format_html
from .models import UserProfile, DashboardLog
from django.contrib import admin, messages
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role_badge', 'role','phone', 'created_at')
    list_editable = ('role',)  # ← assigner le rôle en 1 clic

    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone')
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations de profil', {
            'fields': ('role', 'phone', 'avatar')
        }),
    )
    


    def role_badge(self, obj):
        if obj.role == 'station_manager':
            return format_html(
                '<span style="background:#28a745;color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;font-weight:bold;">MANAGER</span>'
            )
        elif obj.role == 'content_editor':
            return format_html(
                '<span style="background:#17a2b8;color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;">ÉDITEUR</span>'
            )

        elif obj.role == 'journaliste':
            return format_html(
                '<span style="background:#fd7e14;color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;">JOURNALISTE</span>'
            )
        else:
            return format_html(
                '<span style="background:#6c757d;color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;">AUCUN ACCÈS</span>'
            )
    role_badge.short_description = 'Rôle'


@admin.register(DashboardLog)
class DashboardLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'model_name', 'object_id', 'timestamp')
    list_filter = ('model_name', 'timestamp')
    search_fields = ('user__username', 'action', 'details')
    readonly_fields = ('user', 'action', 'model_name', 'object_id', 'details', 'timestamp')
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        """Logs are created automatically"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Logs cannot be modified"""
        return False
    


# ── Actions groupées ──────────────────────────────────────────

def assigner_role_manager(modeladmin, request, queryset):
    for user in queryset:
        if not user.is_superuser:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'station_manager'
            profile.save()
    messages.success(request, f'Rôle Manager assigné à {queryset.count()} utilisateur(s).')

assigner_role_manager.short_description = '🎯 Assigner le rôle Manager'


def assigner_role_editeur(modeladmin, request, queryset):
    for user in queryset:
        if not user.is_superuser:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'content_editor'
            profile.save()
    messages.success(request, f'Rôle Éditeur assigné à {queryset.count()} utilisateur(s).')

assigner_role_editeur.short_description = '✏️ Assigner le rôle Éditeur'

def assigner_role_journaliste(modeladmin, request, queryset):
    for user in queryset:
        if not user.is_superuser:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'journaliste'
            profile.save()
    messages.success(request, f'Rôle Journaliste assigné à {queryset.count()} utilisateur(s).')

assigner_role_journaliste.short_description = '📰 Assigner le rôle Journaliste'
def retirer_acces_dashboard(modeladmin, request, queryset):
    for user in queryset:
        if not user.is_superuser:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'none'
            profile.save()
    messages.success(request, f'Accès dashboard retiré pour {queryset.count()} utilisateur(s).')

retirer_acces_dashboard.short_description = '🚫 Retirer l\'accès dashboard'


# ── UserAdmin étendu ──────────────────────────────────────────

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil dashboard'
    fields = ('role', 'phone', 'avatar')


class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    actions = [assigner_role_manager, assigner_role_editeur,assigner_role_journaliste, retirer_acces_dashboard]
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')

    def get_role(self, obj):
        if obj.is_superuser:
            return format_html(
                '<span style="background:#dc3545;color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;font-weight:bold;">SUPERUSER</span>'
            )
        if hasattr(obj, 'profile'):
            role = obj.profile.role
            colors = {
                'station_manager': '#28a745',
                'content_editor': '#17a2b8',
                 'journaliste': '#fd7e14',  # ← ajouter
                'none': '#6c757d',
            }
            labels = {
                'station_manager': 'MANAGER',
                'content_editor': 'ÉDITEUR',
                'journaliste': 'JOURNALISTE',  # ← ajouter
                'none': 'AUCUN ACCÈS',
            }
            return format_html(
                '<span style="background:{};color:white;padding:3px 10px;'
                'border-radius:3px;font-size:11px;">{}</span>',
                colors.get(role, '#6c757d'),
                labels.get(role, role.upper())
            )
        return '—'
    get_role.short_description = 'Rôle dashboard'


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)