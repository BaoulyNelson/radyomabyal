from django.contrib import admin
from django.utils.html import format_html
from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject_display', 'read_badge', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')
    date_hierarchy = 'created_at'
    
    fields = ('name', 'email', 'subject', 'message', 'is_read', 'created_at')
    
    def subject_display(self, obj):
        if obj.subject:
            return obj.subject
        return format_html('<em style="color: #999;">Pas de sujet</em>')
    subject_display.short_description = 'Sujet'
    
    def read_badge(self, obj):
        if obj.is_read:
            return format_html(
                '<span style="color: #6c757d;">✓ Lu</span>'
            )
        return format_html(
            '<span style="background: #007bff; color: white; padding: 2px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">● NOUVEAU</span>'
        )
    read_badge.short_description = 'Statut'
    
    def has_add_permission(self, request):
        """Prevent manual creation of messages"""
        return False
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} message(s) marqué(s) comme lu(s).')
    mark_as_read.short_description = "Marquer comme lu"
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} message(s) marqué(s) comme non lu(s).')
    mark_as_unread.short_description = "Marquer comme non lu"