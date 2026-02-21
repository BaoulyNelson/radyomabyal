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
        'prenom': 'Jean',
        'nom': 'Baptiste',
        'email': 'jean.baptiste@radyomabyal.com',
        'role': 'Animateur principal',
        'bio': 'Jean est la voix du matin de RadyoMabyalFM depuis plus de 5 ans.',
        'facebook': 'https://facebook.com/jeanbaptiste',
        'twitter': '',
        'instagram': '',
    },
    {
        'prenom': 'Marie',
        'nom': 'Louisette',
        'email': 'marie.louisette@radyomabyal.com',
        'role': 'Animatrice culturelle',
        'bio': 'Marie anime les emissions culturelles et musicales de la station.',
        'facebook': '',
        'twitter': 'https://twitter.com/marielouisette',
        'instagram': '',
    },
    {
        'prenom': 'Pierre',
        'nom': 'Desroches',
        'email': 'pierre.desroches@radyomabyal.com',
        'role': 'Journaliste / Animateur',
        'bio': "Pierre couvre l'actualite nationale et internationale.",
        'facebook': 'https://facebook.com/pierredesroches',
        'twitter': '',
        'instagram': 'https://instagram.com/pierredesroches',
    },
    {
        'prenom': 'Claudette',
        'nom': 'Moise',
        'email': 'claudette.moise@radyomabyal.com',
        'role': 'Animatrice soiree',
        'bio': 'Claudette anime les soirees musicales et les debats en direct.',
        'facebook': '',
        'twitter': '',
        'instagram': 'https://instagram.com/claudettemoise',
    },
    {
        'prenom': 'Reginald',
        'nom': 'Joseph',
        'email': 'reginald.joseph@radyomabyal.com',
        'role': 'Animateur sportif',
        'bio': 'Reginald est le specialiste sport de la station.',
        'facebook': 'https://facebook.com/reginaldjoseph',
        'twitter': 'https://twitter.com/reginaldjoseph',
        'instagram': '',
    },
    {
        'prenom': 'Nadege',
        'nom': 'Fleurant',
        'email': 'nadege.fleurant@radyomabyal.com',
        'role': 'Animatrice weekend',
        'bio': 'Nadege apporte bonne humeur et energie chaque weekend.',
        'facebook': '',
        'twitter': '',
        'instagram': 'https://instagram.com/nadegefleurant',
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