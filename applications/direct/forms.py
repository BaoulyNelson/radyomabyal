from django import forms
from django.core.exceptions import ValidationError

from applications.emissions.models import Emission
from .models import MessageAuditeur


class MessageAuditeurForm(forms.ModelForm):
    class Meta:
        model = MessageAuditeur
        fields = ("nom", "courriel", "emission", "message", "fichier_audio")
        widgets = {
            "nom": forms.TextInput(attrs={"autocomplete": "name"}),
            "courriel": forms.EmailInput(attrs={"autocomplete": "email"}),
            "emission": forms.Select(),
            "message": forms.Textarea(attrs={"rows": 5, "maxlength": 1000}),
            "fichier_audio": forms.ClearableFileInput(
                attrs={"accept": ".mp3,.wav,.ogg,.m4a,.webm,audio/*"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["nom"].required = True
        self.fields["message"].required = False
        self.fields["fichier_audio"].required = False
        self.fields["emission"].required = False
        self.fields["emission"].queryset = Emission.objects.filter(actif=True)

    def clean(self):
        cleaned_data = super().clean()
        message = (cleaned_data.get("message") or "").strip()
        audio = cleaned_data.get("fichier_audio")

        if not message and not audio:
            raise ValidationError("Écris une dédicace ou joins un message vocal.")
        if audio and audio.size > 15 * 1024 * 1024:
            self.add_error(
                "fichier_audio", "Le fichier audio ne doit pas dépasser 15 Mo."
            )

        cleaned_data["message"] = message
        return cleaned_data
