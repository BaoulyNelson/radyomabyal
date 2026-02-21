from django.contrib import admin
from django.utils.html import format_html
from .models import Show, ScheduleBlock


class ScheduleBlockInline(admin.TabularInline):
    model = ScheduleBlock
    extra = 1
    fields = ('day_of_week', 'start_time', 'end_time', 'is_recurring', 'is_active')


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('title', 'get_hosts', 'featured_badge', 'active_badge', 'order', 'updated_at')
    list_filter = ('is_featured', 'is_active', 'created_at')
    search_fields = ('title', 'host__prenom', 'host__nom', 'description')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('order',)
    filter_horizontal = ('host',)
    inlines = [ScheduleBlockInline]

    def get_hosts(self, obj):
        return ", ".join([str(a) for a in obj.host.all()])
    get_hosts.short_description = 'Animateur(s)'

    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'slug', 'host', 'description', 'cover_image')
        }),
        ('Options', {
            'fields': ('is_featured', 'is_active', 'order')
        }),
    )
    
    def featured_badge(self, obj):
        if obj.is_featured:
            return format_html(
                '<span style="background: #ffc107; color: #000; padding: 2px 8px; '
                'border-radius: 3px; font-size: 11px; font-weight: bold;">★ FEATURED</span>'
            )
        return '-'
    featured_badge.short_description = 'Mise en avant'
    
    def active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745;">● Actif</span>'
            )
        return format_html(
            '<span style="color: #dc3545;">○ Inactif</span>'
        )
    active_badge.short_description = 'Statut'


@admin.register(ScheduleBlock)
class ScheduleBlockAdmin(admin.ModelAdmin):
    list_display = ('show', 'day_of_week_name', 'time_range', 'recurring_badge', 'active_badge')
    list_filter = ('day_of_week', 'is_recurring', 'is_active', 'show')
    search_fields = ('show__title',)
    
    fieldsets = (
        ('Émission', {
            'fields': ('show',)
        }),
        ('Horaires', {
            'fields': ('day_of_week', 'start_time', 'end_time')
        }),
        ('Options', {
            'fields': ('is_recurring', 'is_active', 'notes')
        }),
    )
    
    def day_of_week_name(self, obj):
        return obj.get_day_of_week_display()
    day_of_week_name.short_description = 'Jour'
    day_of_week_name.admin_order_field = 'day_of_week'
    
    def time_range(self, obj):
        return f"{obj.start_time.strftime('%H:%M')} - {obj.end_time.strftime('%H:%M')}"
    time_range.short_description = 'Horaire'
    
    def recurring_badge(self, obj):
        if obj.is_recurring:
            return format_html(
                '<span style="color: #17a2b8;">⟲ Récurrent</span>'
            )
        return '-'
    recurring_badge.short_description = 'Type'
    
    def active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="color: #28a745;">● Actif</span>'
            )
        return format_html(
            '<span style="color: #dc3545;">○ Inactif</span>'
        )
    active_badge.short_description = 'Statut'