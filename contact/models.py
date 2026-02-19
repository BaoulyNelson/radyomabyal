from django.db import models


class ContactMessage(models.Model):
    """Store contact form submissions"""
    name = models.CharField(
        max_length=200,
        verbose_name='Nom'
    )
    email = models.EmailField(
        verbose_name='Email'
    )
    subject = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Sujet'
    )
    message = models.TextField(
        verbose_name='Message'
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name='Lu'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'envoi'
    )
    
    class Meta:
        verbose_name = 'Message de contact'
        verbose_name_plural = 'Messages de contact'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.created_at.strftime('%d/%m/%Y %H:%M')}"