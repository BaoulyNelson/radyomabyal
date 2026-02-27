from django.views.generic import TemplateView
from django.shortcuts import render
from core.models import Animateur, Parrain
from shows.models import Show
from podcasts.models import Episode
from live.models import OnAirStatus
from django.views.generic import TemplateView, ListView, DetailView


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
    

