from django.views.generic import TemplateView
from django.shortcuts import render
from shows.models import Show
from podcasts.models import Episode
from live.models import OnAirStatus


class HomeView(TemplateView):
    template_name = 'core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Featured shows
        context['featured_shows'] = Show.objects.filter(is_featured=True, is_active=True)[:3]
        
        # Latest episodes
        context['latest_episodes'] = Episode.objects.select_related('show').filter(
            is_published=True
        ).order_by('-published_date')[:6]
        
        # Current on-air status
        try:
            context['on_air_status'] = OnAirStatus.get_current()
        except:
            context['on_air_status'] = None
        
        return context


class AboutView(TemplateView):
    template_name = 'core/about.html'


class PrivacyView(TemplateView):
    template_name = 'core/privacy.html'


class TermsView(TemplateView):
    template_name = 'core/terms.html'