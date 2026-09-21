from django.views.generic import FormView
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.conf import settings
from .forms import FormulaireContact


class VueContact(FormView):
    template_name = "contact/contact.html"
    form_class = FormulaireContact
    success_url = reverse_lazy("contact:contacter")

    def form_valid(self, form):
        # Save the message to database
        message_contact = form.save()

        # Try to send email notification
        try:
            sujet = f"[RadyoMabyalFM] Nouveau message de {message_contact.nom}"
            message_body = f"""
Nouveau message de contact reçu:

Nom: {message_contact.nom}
Email: {message_contact.courriel}
Sujet: {message_contact.sujet or 'Pas de sujet'}

Message:
{message_contact.contenu}

---
Message reçu le {message_contact.cree_le.strftime('%d/%m/%Y à %H:%M')}
            """

            send_mail(
                subject=sujet,
                message=message_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.CONTACT_EMAIL],
                fail_silently=True,
            )
        except Exception as e:
            # Log the error but don't show it to user
            print(f"Email sending failed: {e}")

        messages.success(
            self.request,
            "Votre message a été envoyé avec succès! Nous vous répondrons dans les plus brefs délais.",
        )

        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Une erreur s'est produite. Veuillez vérifier les informations saisies.",
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["numero_whatsapp"] = settings.WHATSAPP_NUMBER
        return context
