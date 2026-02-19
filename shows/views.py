from django.views.generic import ListView, DetailView
from django.shortcuts import render
from .models import Show, ScheduleBlock


class ShowListView(ListView):
    model = Show
    template_name = 'shows/show_list.html'
    context_object_name = 'shows'
    paginate_by = 12
    
    def get_queryset(self):
        return Show.objects.filter(is_active=True).order_by('order', 'title')


class ShowDetailView(DetailView):
    model = Show
    template_name = 'shows/show_detail.html'
    context_object_name = 'show'
    
    def get_queryset(self):
        return Show.objects.filter(is_active=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['schedule_blocks'] = self.object.get_schedule_blocks()
        context['latest_episodes'] = self.object.get_latest_episodes(count=10)
        return context


def schedule_view(request):
    """Weekly schedule grid view"""
    
    # Get all schedule blocks grouped by day
    schedule_data = {}
    for day_num in range(7):
        day_name = dict(ScheduleBlock.DAYS_OF_WEEK)[day_num]
        blocks = ScheduleBlock.objects.filter(
            day_of_week=day_num,
            is_active=True
        ).select_related('show').order_by('start_time')
        schedule_data[day_name] = blocks
    
    context = {
        'schedule_data': schedule_data,
        'days_of_week': [day[1] for day in ScheduleBlock.DAYS_OF_WEEK]
    }
    
    return render(request, 'shows/schedule.html', context)