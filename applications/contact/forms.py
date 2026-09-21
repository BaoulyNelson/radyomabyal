from django import forms
from .models import MessageContact


class FormulaireContact(forms.ModelForm):
    class Meta:
        model = MessageContact
        fields = ["nom", "courriel", "sujet", "contenu"]
        widgets = {
            "nom": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Votre nom complet"}
            ),
            "courriel": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "radyomabyalfm@gmail.com",
                }
            ),
            "sujet": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Sujet (optionnel)"}
            ),
            "contenu": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "placeholder": "Votre message...",
                }
            ),
        }
