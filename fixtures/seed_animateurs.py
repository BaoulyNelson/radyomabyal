# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'radyomabyal.settings')

import django
django.setup()

from core.models import Animateur

animateurs = [
    {
        'prenom': 'Jonel',
        'nom': 'Marc',
        'email': 'jonel.marc@radyomabyal.com',
        'role': 'Animateur principal',
        'bio': 'Jonel est la voix du matin de RadyoMabyalFM depuis plus de 5 ans.',
        'facebook': 'https://facebook.com/jonelmarc',
        'twitter': '',
        'instagram': '',
    },
    {
        'prenom': 'Ronaldo',
        'nom': 'Pierre',
        'email': 'ronaldo.pierre@radyomabyal.com',
        'role': 'Animatrice culturelle',
        'bio': 'Ronaldo anime les emissions culturelles et musicales de la station.',
        'facebook': '',
        'twitter': 'https://twitter.com/ronaldopierre',
        'instagram': '',
    },
    {
        'prenom': 'Point du Jour',
        'nom': 'Robert',
        'email': 'pointdujour.robert@radyomabyal.com',
        'role': 'Journaliste / Animateur',
        'bio': "Robert couvre l'actualite nationale et internationale.",
        'facebook': 'https://facebook.com/pointdujourrobert',
        'twitter': '',
        'instagram': 'https://instagram.com/pointdujourrobert',
    },
    {
        'prenom': 'Manno',
        'nom': 'Dossous',
        'email': 'manno.dossous@radyomabyal.com',
        'role': 'Animatrice soiree',
        'bio': 'Manno anime les soirees musicales et les debats en direct.',
        'facebook': '',
        'twitter': '',
        'instagram': 'https://instagram.com/mannodossous',
    },
    {
        'prenom': 'Guito',
        'nom': 'Marc',
        'email': 'guito.marc@radyomabyal.com',
        'role': 'Animateur sportif',
        'bio': 'Guito est le specialiste sport de la station.',
        'facebook': 'https://facebook.com/guitomarc',
        'twitter': 'https://twitter.com/guitomarc',
        'instagram': '',
    },
    {
        'prenom': 'Matthieu',
        'nom': 'Thomas',
        'email': 'matthieu.thomas@radyomabyal.com',
        'role': 'Animatrice weekend',
        'bio': 'Matthieu apporte bonne humeur et energie chaque weekend.',
        'facebook': '',
        'twitter': '',
        'instagram': 'https://instagram.com/matthieuthomas',
    },
]

created = 0
skipped = 0

for data in animateurs:
    obj, is_new = Animateur.objects.get_or_create(
        email=data['email'],
        defaults=data
    )
    if is_new:
        print("Cree : {} {}".format(obj.prenom, obj.nom))
        created += 1
    else:
        print("Deja existant : {} {}".format(obj.prenom, obj.nom))
        skipped += 1

print("\n{} animateur(s) cree(s), {} ignore(s).".format(created, skipped))