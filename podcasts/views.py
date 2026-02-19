from django.views.generic import ListView, DetailView
from django.db.models import Q
from .models import Episode, Tag


class EpisodeListView(ListView):
    model = Episode
    template_name = 'podcasts/episode_list.html'
    context_object_name = 'episodes'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Episode.objects.filter(is_published=True).select_related('show')
        
        # Filter by show
        show_slug = self.request.GET.get('show')
        if show_slug:
            queryset = queryset.filter(show__slug=show_slug)
        
        # Filter by tag
        tag_slug = self.request.GET.get('tag')
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug)
        
        # Search
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(show__title__icontains=search_query)
            )
        
        return queryset.distinct().order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tags'] = Tag.objects.all()
        context['current_tag'] = self.request.GET.get('tag', '')
        context['current_show'] = self.request.GET.get('show', '')
        context['search_query'] = self.request.GET.get('q', '')
        return context


class EpisodeDetailView(DetailView):
    model = Episode
    template_name = 'podcasts/episode_detail.html'
    context_object_name = 'episode'
    
    def get_queryset(self):
        return Episode.objects.filter(is_published=True).select_related('show').prefetch_related('tags')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Related episodes from the same show
        context['related_episodes'] = Episode.objects.filter(
            show=self.object.show,
            is_published=True
        ).exclude(pk=self.object.pk).order_by('-published_date')[:4]
        
        return context