from django.views.generic import FormView
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactForm


class ContactView(FormView):
    template_name = 'contact/contact.html'
    form_class = ContactForm
    success_url = reverse_lazy('contact:contact')
    
    def form_valid(self, form):
        # Save the message to database
        contact_message = form.save()
        
        # Try to send email notification
        try:
            subject = f"[RadyoMabyalFM] Nouveau message de {contact_message.name}"
            message_body = f"""
Nouveau message de contact reçu:

Nom: {contact_message.name}
Email: {contact_message.email}
Sujet: {contact_message.subject or 'Pas de sujet'}

Message:
{contact_message.message}

---
Message reçu le {contact_message.created_at.strftime('%d/%m/%Y à %H:%M')}
            """
            
            send_mail(
                subject=subject,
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
            'Votre message a été envoyé avec succès! Nous vous répondrons dans les plus brefs délais.'
        )
        
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(
            self.request,
            'Une erreur s\'est produite. Veuillez vérifier les informations saisies.'
        )
        return super().form_invalid(form)
    
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['whatsapp_number'] = settings.WHATSAPP_NUMBER
        return context