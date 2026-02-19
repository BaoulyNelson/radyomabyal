from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.db.models import Q
from django.core.paginator import Paginator

from .decorators import dashboard_required, station_manager_required
from .forms import (
    DashboardLoginForm, StationSettingsForm, ShowForm, ScheduleBlockForm,
    EpisodeForm, TagForm, OnAirStatusForm
)
from .utils import log_dashboard_action, get_dashboard_stats

from core.models import StationSettings
from shows.models import Show, ScheduleBlock
from podcasts.models import Episode, Tag
from live.models import OnAirStatus
from contact.models import ContactMessage


# ============================================
# Authentication Views
# ============================================

def dashboard_login(request):
    """Custom login view for dashboard"""
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    
    if request.method == 'POST':
        form = DashboardLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Log the login
            log_dashboard_action(user, 'Connexion au dashboard')
            
            messages.success(request, f'Bienvenue, {user.get_full_name() or user.username}!')
            
            # Redirect to next or dashboard index
            next_url = request.GET.get('next', 'dashboard:index')
            return redirect(next_url)
        else:
            messages.error(request, 'Identifiants invalides. Veuillez réessayer.')
    else:
        form = DashboardLoginForm()
    
    return render(request, 'registration/auth.html', {'form': form})





# ============================================
# Dashboard Home
# ============================================

@dashboard_required
def dashboard_index(request):
    """Dashboard home page with overview"""
    stats = get_dashboard_stats()
    recent_messages = ContactMessage.objects.order_by('-created_at')[:5]
    on_air_status = OnAirStatus.get_current()
    
    context = {
        'stats': stats,
        'recent_messages': recent_messages,
        'on_air_status': on_air_status,
    }
    
    return render(request, 'dashboard/index.html', context)


# ============================================
# Station Settings
# ============================================

@station_manager_required
def station_settings_view(request):
    """View and edit station settings"""
    settings_obj = StationSettings.get_settings()
    
    if request.method == 'POST':
        form = StationSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                'Modification de la configuration de la station',
                'StationSettings',
                settings_obj.id
            )
            messages.success(request, 'Configuration de la station mise à jour avec succès!')
            return redirect('dashboard:station_settings')
    else:
        form = StationSettingsForm(instance=settings_obj)
    
    return render(request, 'dashboard/station/settings.html', {'form': form, 'settings': settings_obj})


# ============================================
# Shows Management
# ============================================

@dashboard_required
def shows_list(request):
    """List all shows"""
    shows = Show.objects.all().order_by('order', 'title')
    
    # Search
    search_query = request.GET.get('q', '')
    if search_query:
        shows = shows.filter(
            Q(title__icontains=search_query) |
            Q(host__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(shows, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'dashboard/shows/list.html', {
        'page_obj': page_obj,
        'search_query': search_query
    })


@dashboard_required
def show_create(request):
    """Create a new show"""
    if request.method == 'POST':
        form = ShowForm(request.POST, request.FILES)
        if form.is_valid():
            show = form.save()
            log_dashboard_action(
                request.user,
                f'Création de l\'émission "{show.title}"',
                'Show',
                show.id
            )
            messages.success(request, f'Émission "{show.title}" créée avec succès!')
            return redirect('dashboard:shows_list')
    else:
        form = ShowForm()
    
    return render(request, 'dashboard/shows/form.html', {
        'form': form,
        'action': 'Créer',
        'title': 'Nouvelle émission'
    })


@dashboard_required
def show_edit(request, pk):
    """Edit an existing show"""
    show = get_object_or_404(Show, pk=pk)
    
    if request.method == 'POST':
        form = ShowForm(request.POST, request.FILES, instance=show)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                f'Modification de l\'émission "{show.title}"',
                'Show',
                show.id
            )
            messages.success(request, f'Émission "{show.title}" modifiée avec succès!')
            return redirect('dashboard:shows_list')
    else:
        form = ShowForm(instance=show)
    
    return render(request, 'dashboard/shows/form.html', {
        'form': form,
        'show': show,
        'action': 'Modifier',
        'title': f'Modifier "{show.title}"'
    })


@dashboard_required
def show_delete(request, pk):
    """Delete a show"""
    show = get_object_or_404(Show, pk=pk)
    
    if request.method == 'POST':
        title = show.title
        log_dashboard_action(
            request.user,
            f'Suppression de l\'émission "{title}"',
            'Show',
            show.id
        )
        show.delete()
        messages.success(request, f'Émission "{title}" supprimée avec succès!')
        return redirect('dashboard:shows_list')
    
    return render(request, 'dashboard/shows/delete_confirm.html', {'show': show})


# ============================================
# Schedule Management
# ============================================

@dashboard_required
def schedule_list(request):
    """List all schedule blocks"""
    schedule_blocks = ScheduleBlock.objects.select_related('show').order_by('day_of_week', 'start_time')
    
    # Group by day
    schedule_by_day = {}
    for block in schedule_blocks:
        day_name = block.get_day_of_week_display()
        if day_name not in schedule_by_day:
            schedule_by_day[day_name] = []
        schedule_by_day[day_name].append(block)
    
    return render(request, 'dashboard/schedule/list.html', {'schedule_by_day': schedule_by_day})


@dashboard_required
def schedule_create(request):
    """Create a new schedule block"""
    if request.method == 'POST':
        form = ScheduleBlockForm(request.POST)
        if form.is_valid():
            block = form.save()
            log_dashboard_action(
                request.user,
                f'Création d\'un créneau horaire pour "{block.show.title}"',
                'ScheduleBlock',
                block.id
            )
            messages.success(request, 'Créneau horaire créé avec succès!')
            return redirect('dashboard:schedule_list')
    else:
        form = ScheduleBlockForm()
    
    return render(request, 'dashboard/schedule/form.html', {
        'form': form,
        'action': 'Créer',
        'title': 'Nouveau créneau horaire'
    })


@dashboard_required
def schedule_edit(request, pk):
    """Edit an existing schedule block"""
    block = get_object_or_404(ScheduleBlock, pk=pk)
    
    if request.method == 'POST':
        form = ScheduleBlockForm(request.POST, instance=block)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                f'Modification du créneau horaire pour "{block.show.title}"',
                'ScheduleBlock',
                block.id
            )
            messages.success(request, 'Créneau horaire modifié avec succès!')
            return redirect('dashboard:schedule_list')
    else:
        form = ScheduleBlockForm(instance=block)
    
    return render(request, 'dashboard/schedule/form.html', {
        'form': form,
        'block': block,
        'action': 'Modifier',
        'title': 'Modifier le créneau'
    })


@dashboard_required
def schedule_delete(request, pk):
    """Delete a schedule block"""
    block = get_object_or_404(ScheduleBlock, pk=pk)
    
    if request.method == 'POST':
        show_title = block.show.title
        log_dashboard_action(
            request.user,
            f'Suppression d\'un créneau horaire pour "{show_title}"',
            'ScheduleBlock',
            block.id
        )
        block.delete()
        messages.success(request, 'Créneau horaire supprimé avec succès!')
        return redirect('dashboard:schedule_list')
    
    return render(request, 'dashboard/schedule/delete_confirm.html', {'schedule_block': block})

# ============================================
# Episodes Management
# ============================================

@dashboard_required
def episodes_list(request):
    """List all episodes"""
    episodes = Episode.objects.select_related('show').prefetch_related('tags').order_by('-published_date')
    
    # Filters
    show_id = request.GET.get('show')
    if show_id:
        episodes = episodes.filter(show_id=show_id)
    
    tag_slug = request.GET.get('tag')
    if tag_slug:
        episodes = episodes.filter(tags__slug=tag_slug)
    
    search_query = request.GET.get('q', '')
    if search_query:
        episodes = episodes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(episodes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # For filters
    all_shows = Show.objects.filter(is_active=True)
    all_tags = Tag.objects.all()
    
    return render(request, 'dashboard/episodes/list.html', {
        'page_obj': page_obj,
        'search_query': search_query,
        'all_shows': all_shows,
        'all_tags': all_tags,
        'selected_show': show_id,
        'selected_tag': tag_slug
    })


@dashboard_required
def episode_create(request):
    """Create a new episode"""
    if request.method == 'POST':
        form = EpisodeForm(request.POST, request.FILES)
        if form.is_valid():
            episode = form.save()
            log_dashboard_action(
                request.user,
                f'Création de l\'épisode "{episode.title}"',
                'Episode',
                episode.id
            )
            messages.success(request, f'Épisode "{episode.title}" créé avec succès!')
            return redirect('dashboard:episodes_list')
    else:
        form = EpisodeForm()
    
    return render(request, 'dashboard/episodes/form.html', {
        'form': form,
        'action': 'Créer',
        'title': 'Nouvel épisode'
    })


@dashboard_required
def episode_edit(request, pk):
    """Edit an existing episode"""
    episode = get_object_or_404(Episode, pk=pk)
    
    if request.method == 'POST':
        form = EpisodeForm(request.POST, request.FILES, instance=episode)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                f'Modification de l\'épisode "{episode.title}"',
                'Episode',
                episode.id
            )
            messages.success(request, f'Épisode "{episode.title}" modifié avec succès!')
            return redirect('dashboard:episodes_list')
    else:
        form = EpisodeForm(instance=episode)
    
    return render(request, 'dashboard/episodes/form.html', {
        'form': form,
        'episode': episode,
        'action': 'Modifier',
        'title': f'Modifier "{episode.title}"'
    })


@dashboard_required
def episode_delete(request, pk):
    """Delete an episode"""
    episode = get_object_or_404(Episode, pk=pk)
    
    if request.method == 'POST':
        title = episode.title
        log_dashboard_action(
            request.user,
            f'Suppression de l\'épisode "{title}"',
            'Episode',
            episode.id
        )
        episode.delete()
        messages.success(request, f'Épisode "{title}" supprimé avec succès!')
        return redirect('dashboard:episodes_list')
    
    return render(request, 'dashboard/episodes/delete_confirm.html', {'episode': episode})


# ============================================
# Tags Management
# ============================================

@dashboard_required
def tags_list(request):
    """List all tags"""
    tags = Tag.objects.all().order_by('name')
    return render(request, 'dashboard/tags/list.html', {'tags': tags})


@dashboard_required
def tag_create(request):
    """Create a new tag"""
    if request.method == 'POST':
        form = TagForm(request.POST)
        if form.is_valid():
            tag = form.save()
            log_dashboard_action(
                request.user,
                f'Création du tag "{tag.name}"',
                'Tag',
                tag.id
            )
            messages.success(request, f'Tag "{tag.name}" créé avec succès!')
            return redirect('dashboard:tags_list')
    else:
        form = TagForm()
    
    return render(request, 'dashboard/tags/form.html', {
        'form': form,
        'action': 'Créer',
        'title': 'Nouveau tag'
    })


@dashboard_required
def tag_edit(request, pk):
    """Edit an existing tag"""
    tag = get_object_or_404(Tag, pk=pk)
    
    if request.method == 'POST':
        form = TagForm(request.POST, instance=tag)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                f'Modification du tag "{tag.name}"',
                'Tag',
                tag.id
            )
            messages.success(request, f'Tag "{tag.name}" modifié avec succès!')
            return redirect('dashboard:tags_list')
    else:
        form = TagForm(instance=tag)
    
    return render(request, 'dashboard/tags/form.html', {
        'form': form,
        'tag': tag,
        'action': 'Modifier',
        'title': f'Modifier "{tag.name}"'
    })


@dashboard_required
def tag_delete(request, pk):
    """Delete a tag"""
    tag = get_object_or_404(Tag, pk=pk)
    
    if request.method == 'POST':
        name = tag.name
        log_dashboard_action(
            request.user,
            f'Suppression du tag "{name}"',
            'Tag',
            tag.id
        )
        tag.delete()
        messages.success(request, f'Tag "{name}" supprimé avec succès!')
        return redirect('dashboard:tags_list')
    
    return render(request, 'dashboard/tags/delete_confirm.html', {'tag': tag})


# ============================================
# Contact Messages
# ============================================

@dashboard_required
def messages_list(request):
    """List all contact messages"""
    messages_qs = ContactMessage.objects.order_by('-created_at')
    
    # Filter by read status
    filter_status = request.GET.get('status')
    if filter_status == 'unread':
        messages_qs = messages_qs.filter(is_read=False)
    elif filter_status == 'read':
        messages_qs = messages_qs.filter(is_read=True)
    
    # Pagination
    paginator = Paginator(messages_qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'dashboard/messages/list.html', {
        'page_obj': page_obj,
        'filter_status': filter_status
    })


@dashboard_required
def message_detail(request, pk):
    """View a contact message and mark as read"""
    message = get_object_or_404(ContactMessage, pk=pk)
    
    # Mark as read when viewed
    if not message.is_read:
        message.is_read = True
        message.save()
        log_dashboard_action(
            request.user,
            f'Lecture du message de {message.name}',
            'ContactMessage',
            message.id
        )
    
    return render(request, 'dashboard/messages/detail.html', {'message': message})


@dashboard_required
def message_delete(request, pk):
    """Delete a contact message"""
    message = get_object_or_404(ContactMessage, pk=pk)
    
    if request.method == 'POST':
        sender_name = message.name
        log_dashboard_action(
            request.user,
            f'Suppression du message de {sender_name}',
            'ContactMessage',
            message.id
        )
        message.delete()
        messages.success(request, 'Message supprimé avec succès!')
        return redirect('dashboard:messages_list')
    
    return render(request, 'dashboard/messages/delete_confirm.html', {'message': message})


# ============================================
# On Air Status
# ============================================

@dashboard_required
def onair_status(request):
    """Quick update of on-air status"""
    status = OnAirStatus.get_current()
    
    if request.method == 'POST':
        form = OnAirStatusForm(request.POST, instance=status)
        if form.is_valid():
            form.save()
            log_dashboard_action(
                request.user,
                'Mise à jour du statut antenne',
                'OnAirStatus',
                status.id
            )
            messages.success(request, 'Statut antenne mis à jour!')
            return redirect('dashboard:onair_status')
    else:
        form = OnAirStatusForm(instance=status)
    
    return render(request, 'dashboard/onair.html', {'form': form, 'status': status})