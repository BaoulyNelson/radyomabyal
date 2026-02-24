from django import forms
from django.contrib.auth.forms import AuthenticationForm
from core.models import StationSettings
from shows.models import Show, ScheduleBlock
from podcasts.models import Episode, Tag
from live.models import OnAirStatus
# Taille max image : 5 Mo
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Taille max vidéo locale : 200 Mo
MAX_VIDEO_SIZE = 200 * 1024 * 1024

ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']
ALLOWED_VIDEO_TYPES = ['video/mp4', 'video/webm']

# class DashboardLoginForm(AuthenticationForm):
#     """Custom login form for dashboard"""
#     username = forms.CharField(
#         widget=forms.TextInput(attrs={
#             'class': 'form-control',
#             'placeholder': 'Nom d\'utilisateur',
#             'autofocus': True
#         })
#     )
#     password = forms.CharField(
#         widget=forms.PasswordInput(attrs={
#             'class': 'form-control',
#             'placeholder': 'Mot de passe'
#         })
#     )


class StationSettingsForm(forms.ModelForm):
    """Form for editing station settings"""
    class Meta:
        model = StationSettings
        fields = [
            'name', 'frequency', 'slogan', 'description', 'logo',
            'primary_color', 'secondary_color', 'accent_color',
            'icecast_stream_url',
            'facebook_url', 'twitter_url', 'instagram_url', 'youtube_url', 'tiktok_url',
            'email', 'phone', 'address',
            'meta_description', 'meta_keywords'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'frequency': forms.TextInput(attrs={'class': 'form-control'}),
            'slogan': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
            'primary_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'secondary_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'accent_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'icecast_stream_url': forms.URLInput(attrs={'class': 'form-control'}),
            'facebook_url': forms.URLInput(attrs={'class': 'form-control'}),
            'twitter_url': forms.URLInput(attrs={'class': 'form-control'}),
            'instagram_url': forms.URLInput(attrs={'class': 'form-control'}),
            'youtube_url': forms.URLInput(attrs={'class': 'form-control'}),
            'tiktok_url': forms.URLInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'meta_keywords': forms.TextInput(attrs={'class': 'form-control'}),
        }



class ShowForm(forms.ModelForm):
    """Form for creating/editing shows"""
    
    class Meta:
        model = Show
        fields = ['title', 'slug', 'host', 'description', 'cover_image', 'is_featured', 'is_active', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'host': forms.SelectMultiple(attrs={'class': 'form-select'}),  # ← changement
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        
from django import forms
from shows.models import Animateur


class AnimateurForm(forms.ModelForm):
    class Meta:
        model = Animateur
        fields = [
            'prenom', 'nom', 'email', 'role',
            'bio', 'logo', 'facebook', 'twitter',
            'instagram', 'is_featured'
        ]
        widgets = {
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de famille'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com'
            }),
            'role': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Animateur principal, Chroniqueur...'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Courte biographie de l\'animateur...'
            }),
            'logo': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'facebook': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://facebook.com/...'
            }),
            'twitter': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://twitter.com/...'
            }),
            'instagram': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://instagram.com/...'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'prenom': 'Prénom',
            'nom': 'Nom',
            'email': 'Email',
            'role': 'Rôle / Titre',
            'bio': 'Biographie',
            'logo': 'Photo',
            'facebook': 'Facebook',
            'twitter': 'Twitter / X',
            'instagram': 'Instagram',
            'is_featured': 'Mettre en avant sur la page d\'accueil',
        }    
class ScheduleBlockForm(forms.ModelForm):
    """Form for creating/editing schedule blocks"""
    class Meta:
        model = ScheduleBlock
        fields = ['show', 'day_of_week', 'start_time', 'end_time', 'is_recurring', 'is_active', 'notes']
        widgets = {
            'show': forms.Select(attrs={'class': 'form-select'}),
            'day_of_week': forms.Select(attrs={'class': 'form-select'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'is_recurring': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EpisodeForm(forms.ModelForm):
    """Form for creating/editing episodes"""
    class Meta:
        model = Episode
        fields = [
            'show', 'title', 'slug', 'description', 'cover_image',
            'audio_file', 'audio_url', 'duration',
            'published_date', 'is_published', 'is_featured', 'tags',
            'meta_description'
        ]
        widgets = {
            'show': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'cover_image': forms.FileInput(attrs={'class': 'form-control'}),
            'audio_file': forms.FileInput(attrs={'class': 'form-control'}),
            'audio_url': forms.URLInput(attrs={'class': 'form-control'}),
            'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'HH:MM:SS'}),
            'published_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '5'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class TagForm(forms.ModelForm):
    """Form for creating/editing tags"""
    class Meta:
        model = Tag
        fields = ['name', 'slug']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
        }


class OnAirStatusForm(forms.ModelForm):
    """Form for updating on-air status"""
    class Meta:
        model = OnAirStatus
        fields = ['current_show', 'custom_message', 'is_live']
        widgets = {
            'current_show': forms.Select(attrs={'class': 'form-select'}),
            'custom_message': forms.TextInput(attrs={'class': 'form-control'}),
            'is_live': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        
        
        
from django import forms
from core.models import Actualite, Parrain
from shows.models import Show


class ActualiteForm(forms.ModelForm):
    class Meta:
        model = Actualite
        fields = ['titre', 'contenu', 'image',  'video_url', 'video_fichier', 'statut', 'emission']
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre de l\'actualité'
            }),
            'contenu': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Contenu de l\'actualité...'
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
              'video_url': forms.URLInput(attrs={
                                 'class': 'form-control',
                                 'placeholder': 'https://www.youtube.com/watch?v=…'
                             }),
            'video_fichier': forms.ClearableFileInput(attrs={
                                 'class': 'form-control',
                                 'accept': 'video/mp4,video/webm'
                             }),
            'statut': forms.Select(attrs={
                'class': 'form-select'
            }),
            'emission': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
        labels = {
            'titre': 'Titre',
            'contenu': 'Contenu',
            'image': 'Image de couverture',
             'video_url':     'Lien YouTube (optionnel)',
            'video_fichier': 'Vidéo locale (optionnel)',
            'statut': 'Statut',
            'emission': 'Émission liée (optionnel)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['emission'].queryset = Show.objects.filter(is_active=True).order_by('title')
        self.fields['emission'].empty_label = '— Aucune émission —'
        self.fields['emission'].required = False
        
        

    # ── Validation image ─────────────────────────────────────────────────────
    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and hasattr(image, 'size'):
            if image.size > MAX_IMAGE_SIZE:
                raise forms.ValidationError(
                    f'L\'image est trop lourde ({image.size // 1024 // 1024} Mo). Maximum : 5 Mo.'
                )
            if hasattr(image, 'content_type') and image.content_type not in ALLOWED_IMAGE_TYPES:
                raise forms.ValidationError(
                    'Format d\'image non supporté. Utilisez JPG, PNG ou WebP.'
                )
        return image

    # ── Validation vidéo locale ───────────────────────────────────────────────
    def clean_video_fichier(self):
        video = self.cleaned_data.get('video_fichier')
        if video and hasattr(video, 'size'):
            if video.size > MAX_VIDEO_SIZE:
                raise forms.ValidationError(
                    f'La vidéo est trop lourde ({video.size // 1024 // 1024} Mo). Maximum : 200 Mo.'
                )
            if hasattr(video, 'content_type') and video.content_type not in ALLOWED_VIDEO_TYPES:
                raise forms.ValidationError(
                    'Format vidéo non supporté. Utilisez MP4 ou WebM.'
                )
        return video

    # ── Validation croisée : pas les deux sources vidéo en même temps ─────────
    def clean(self):
        cleaned = super().clean()
        url     = cleaned.get('video_url')
        fichier = cleaned.get('video_fichier')
        if url and fichier:
            raise forms.ValidationError(
                'Choisissez soit un lien YouTube, soit une vidéo locale — pas les deux.'
            )
        return cleaned


class ParrainForm(forms.ModelForm):
    class Meta:
        model = Parrain
        fields = ['nom', 'contact', 'logo', 'type_parrainage', 'details']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du parrain / sponsor'
            }),
            'contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+50937000000'
            }),
            'logo': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'type_parrainage': forms.Select(attrs={
                'class': 'form-select'
            }),
            'details': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Détails sur le parrainage, les émissions sponsorisées...'
            }),
        }
        labels = {
            'nom': 'Nom',
            'contact': 'Téléphone',
            'logo': 'Logo',
            'type_parrainage': 'Niveau de parrainage',
            'details': 'Détails',
        }