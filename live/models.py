from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class OnAirStatus(models.Model):
    """
    Singleton model to track current on-air status.
    Can reference a Show or use custom message.
    """
    current_show = models.ForeignKey(
        'shows.Show',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Émission en cours'
    )
    custom_message = models.CharField(
        max_length=200,
        blank=True,
        help_text='Message personnalisé (remplace le titre de l\'émission si renseigné)',
        verbose_name='Message personnalisé'
    )
    is_live = models.BooleanField(
        default=True,
        help_text='Cocher si la station diffuse en direct',
        verbose_name='Diffusion en direct'
    )
    updated_at = models.DateTimeField(auto_now=True)
    use_automatic = models.BooleanField(
        default=True,
        help_text="Déterminer automatiquement selon la programmation",
        verbose_name="Automatique"
    )
    
    class Meta:
        verbose_name = 'Statut antenne'
        verbose_name_plural = 'Statut antenne'
    
    def clean(self):
        """Ensure only one instance exists"""
        if not self.pk and OnAirStatus.objects.exists():
            raise ValidationError('Il ne peut y avoir qu\'un seul statut antenne.')
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        if self.custom_message:
            return self.custom_message
        elif self.current_show:
            return f"En antenne: {self.current_show.title}"
        return "Statut antenne"

    # @classmethod
    # def get_current(cls):
    #     try:
    #         return cls.objects.get(pk=1)
    #     except cls.DoesNotExist:
    #         # Crée sans passer par save() pour contourner le clean()
    #         return cls.objects.create(pk=1, is_live=False)
        
    @classmethod
    def get_current(cls):
        try:
            status = cls.objects.get(pk=1)
        except cls.DoesNotExist:
            status = cls.objects.create(pk=1, is_live=False)

        # Si mode automatique, détermine l'émission selon la programmation
        if status.use_automatic:
            from datetime import datetime
            from shows.models import ScheduleBlock
            now = datetime.now()
            block = ScheduleBlock.objects.filter(
                is_active=True,
                day_of_week=now.weekday(),
                start_time__lte=now.time(),
                end_time__gte=now.time(),
            ).select_related('show').first()

            if block:
                # Créneau trouvé → on remplace
                status.is_live = True
                status.current_show = block.show
            # Sinon → on garde les valeurs manuelles de l'admin

        return status
    
    def get_display_message(self):
        """Get the message to display"""
        if self.custom_message:
            return self.custom_message
        elif self.current_show:
            return self.current_show.title
        return "Musique non-stop"