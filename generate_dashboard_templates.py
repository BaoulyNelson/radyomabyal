#!/usr/bin/env python
"""
Script to generate all dashboard templates
Run from project root: python generate_dashboard_templates.py
"""

import os

# Base directory for templates
BASE_DIR = 'dashboard/templates/dashboard'

# Generic templates content
TEMPLATES = {
    'emissions/form.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}{{ title }}{% endblock %}
{% block page_title %}{{ title }}{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-8"><div class="card">
<div class="card-header"><h5 class="mb-0">{{ title }}</h5></div>
<div class="card-body">
<form method="post" enctype="multipart/form-data">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary"><i class="bi bi-check-circle"></i> Enregistrer</button>
<a href="{% url 'dashboard:shows_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'emissions/delete_confirm.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Supprimer{% endblock %}
{% block page_title %}Confirmation de suppression{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card border-danger">
<div class="card-header bg-danger text-white"><h5 class="mb-0"><i class="bi bi-exclamation-triangle"></i> Confirmer</h5></div>
<div class="card-body">
<p>Confirmer la suppression de : <strong>{{ show.title }}</strong></p>
<form method="post">{% csrf_token %}
<button type="submit" class="btn btn-danger"><i class="bi bi-trash"></i> Supprimer</button>
<a href="{% url 'dashboard:shows_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'schedule/list.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Programmation{% endblock %}
{% block page_title %}Grille horaire{% endblock %}
{% block content %}
<div class="card">
<div class="card-header d-flex justify-content-between align-items-center">
<h5 class="mb-0"><i class="bi bi-calendar-week"></i> Programmation</h5>
<a href="{% url 'dashboard:schedule_create' %}" class="btn btn-primary"><i class="bi bi-plus-circle"></i> Nouveau créneau</a>
</div>
<div class="card-body">
{% for day, blocks in schedule_by_day.items %}
<h6 class="mt-3">{{ day }}</h6>
<ul class="list-group">
{% for block in blocks %}
<li class="list-group-item d-flex justify-content-between align-items-center">
<div><strong>{{ block.start_time|time:"H:i" }} - {{ block.end_time|time:"H:i" }}</strong> : {{ block.show.title }}</div>
<div>
<a href="{% url 'dashboard:schedule_edit' block.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-pencil"></i></a>
<a href="{% url 'dashboard:schedule_delete' block.pk %}" class="btn btn-sm btn-outline-danger"><i class="bi bi-trash"></i></a>
</div>
</li>
{% endfor %}
</ul>
{% endfor %}
</div></div>
{% endblock %}''',

    'schedule/form.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}{{ title }}{% endblock %}
{% block page_title %}{{ title }}{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-8"><div class="card">
<div class="card-body">
<form method="post">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary">Enregistrer</button>
<a href="{% url 'dashboard:schedule_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'schedule/delete_confirm.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Supprimer créneau{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card border-danger">
<div class="card-body">
<p>Supprimer : <strong>{{ block }}</strong></p>
<form method="post">{% csrf_token %}
<button type="submit" class="btn btn-danger">Supprimer</button>
<a href="{% url 'dashboard:schedule_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'episodes/list.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Épisodes{% endblock %}
{% block page_title %}Gestion des épisodes{% endblock %}
{% block content %}
<div class="card">
<div class="card-header d-flex justify-content-between align-items-center">
<h5 class="mb-0"><i class="bi bi-headphones"></i> Épisodes</h5>
<a href="{% url 'dashboard:episode_create' %}" class="btn btn-primary"><i class="bi bi-plus-circle"></i> Nouvel épisode</a>
</div>
<div class="card-body">
{% if page_obj %}
<div class="table-responsive">
<table class="table table-hover">
<thead><tr><th>Titre</th><th>Émission</th><th>Date</th><th>Actions</th></tr></thead>
<tbody>
{% for episode in page_obj %}
<tr>
<td>{{ episode.title }}</td>
<td><span class="badge bg-secondary">{{ episode.show.title }}</span></td>
<td>{{ episode.published_date|date:"d/m/Y" }}</td>
<td>
<a href="{% url 'dashboard:episode_edit' episode.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-pencil"></i></a>
<a href="{% url 'dashboard:episode_delete' episode.pk %}" class="btn btn-sm btn-outline-danger"><i class="bi bi-trash"></i></a>
</td>
</tr>
{% endfor %}
</tbody>
</table>
</div>
{% endif %}
</div></div>
{% endblock %}''',

    'episodes/form.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}{{ title }}{% endblock %}
{% block page_title %}{{ title }}{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-8"><div class="card">
<div class="card-body">
<form method="post" enctype="multipart/form-data">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary">Enregistrer</button>
<a href="{% url 'dashboard:episodes_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'episodes/delete_confirm.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card border-danger">
<div class="card-body">
<p>Supprimer : <strong>{{ episode.title }}</strong></p>
<form method="post">{% csrf_token %}
<button type="submit" class="btn btn-danger">Supprimer</button>
<a href="{% url 'dashboard:episodes_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'tags/list.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Tags{% endblock %}
{% block page_title %}Gestion des tags{% endblock %}
{% block content %}
<div class="card">
<div class="card-header d-flex justify-content-between align-items-center">
<h5 class="mb-0"><i class="bi bi-tags"></i> Tags</h5>
<a href="{% url 'dashboard:tag_create' %}" class="btn btn-primary"><i class="bi bi-plus-circle"></i> Nouveau tag</a>
</div>
<div class="card-body">
<div class="row">
{% for tag in tags %}
<div class="col-md-3 mb-3">
<div class="card">
<div class="card-body">
<h6>{{ tag.name }}</h6>
<a href="{% url 'dashboard:tag_edit' tag.pk %}" class="btn btn-sm btn-outline-primary"><i class="bi bi-pencil"></i></a>
<a href="{% url 'dashboard:tag_delete' tag.pk %}" class="btn btn-sm btn-outline-danger"><i class="bi bi-trash"></i></a>
</div></div></div>
{% endfor %}
</div>
</div></div>
{% endblock %}''',

    'tags/form.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card">
<div class="card-body">
<form method="post">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary">Enregistrer</button>
<a href="{% url 'dashboard:tags_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'tags/delete_confirm.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card border-danger">
<div class="card-body">
<p>Supprimer : <strong>{{ tag.name }}</strong></p>
<form method="post">{% csrf_token %}
<button type="submit" class="btn btn-danger">Supprimer</button>
<a href="{% url 'dashboard:tags_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'messages/list.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Messages{% endblock %}
{% block page_title %}Messages de contact{% endblock %}
{% block content %}
<div class="card">
<div class="card-header"><h5 class="mb-0"><i class="bi bi-envelope"></i> Messages</h5></div>
<div class="card-body">
{% if page_obj %}
<ul class="list-group">
{% for message in page_obj %}
<li class="list-group-item">
<div class="d-flex justify-content-between">
<div>
<h6>{{ message.name }} {% if not message.is_read %}<span class="badge bg-primary">Nouveau</span>{% endif %}</h6>
<p class="mb-1">{{ message.message|truncatewords:20 }}</p>
<small class="text-muted">{{ message.created_at|date:"d/m/Y H:i" }}</small>
</div>
<div>
<a href="{% url 'dashboard:message_detail' message.pk %}" class="btn btn-sm btn-primary">Voir</a>
</div>
</div>
</li>
{% endfor %}
</ul>
{% endif %}
</div></div>
{% endblock %}''',

    'messages/detail.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Message{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-8"><div class="card">
<div class="card-header"><h5 class="mb-0">Message de {{ message.name }}</h5></div>
<div class="card-body">
<p><strong>Email:</strong> {{ message.email }}</p>
<p><strong>Sujet:</strong> {{ message.subject|default:"Aucun" }}</p>
<hr>
<p>{{ message.message|linebreaks }}</p>
<hr>
<small class="text-muted">Reçu le {{ message.created_at|date:"d/m/Y à H:i" }}</small>
<div class="mt-3">
<a href="{% url 'dashboard:messages_list' %}" class="btn btn-outline-secondary">Retour</a>
<a href="{% url 'dashboard:message_delete' message.pk %}" class="btn btn-outline-danger">Supprimer</a>
</div>
</div></div></div></div>
{% endblock %}''',

    'messages/delete_confirm.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card border-danger">
<div class="card-body">
<p>Supprimer le message de : <strong>{{ message.name }}</strong></p>
<form method="post">{% csrf_token %}
<button type="submit" class="btn btn-danger">Supprimer</button>
<a href="{% url 'dashboard:messages_list' %}" class="btn btn-outline-secondary">Annuler</a>
</form></div></div></div></div>
{% endblock %}''',

    'station/settings.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Configuration{% endblock %}
{% block page_title %}Configuration de la station{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-10"><div class="card">
<div class="card-header"><h5 class="mb-0"><i class="bi bi-gear"></i> Paramètres de la station</h5></div>
<div class="card-body">
<form method="post" enctype="multipart/form-data">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary"><i class="bi bi-check-circle"></i> Enregistrer les modifications</button>
</form>
</div></div></div></div>
{% endblock %}''',

    'onair.html': '''{% extends 'dashboard/base_dashboard.html' %}
{% block title %}Statut Antenne{% endblock %}
{% block page_title %}Mise à jour du statut antenne{% endblock %}
{% block content %}
<div class="row"><div class="col-lg-6"><div class="card">
<div class="card-header"><h5 class="mb-0"><i class="bi bi-broadcast"></i> Statut Antenne</h5></div>
<div class="card-body">
<form method="post">{% csrf_token %}{{ form.as_p }}
<button type="submit" class="btn btn-primary">Mettre à jour</button>
</form>
</div></div></div></div>
{% endblock %}''',
}


def create_templates():
    """Create all dashboard templates"""
    created = 0
    skipped = 0
    
    for template_path, content in TEMPLATES.items():
        full_path = os.path.join(BASE_DIR, template_path)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        # Check if file exists
        if os.path.exists(full_path):
            print(f"⏭️  Skipped (exists): {template_path}")
            skipped += 1
            continue
        
        # Write file
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Created: {template_path}")
        created += 1
    
    print(f"\n📊 Summary: {created} created, {skipped} skipped")


if __name__ == '__main__':
    create_templates()