from applications.emissions.models import Emission, CreneauHoraire

# Récupère les émissions existantes
matin = Emission.objects.get(title="Matin Radyo")
rapwoche = Emission.objects.get(title="Rapwoche")
pale = Emission.objects.get(title="Pale Franchman")
sport = Emission.objects.get(title="Sport Chaud")
mizik = Emission.objects.get(title="Mizik Konpa")
musique = Emission.objects.get(title="Musique Non-Stop")
pawol = Emission.objects.get(title="Pawòl Edikasyon")

# Créneaux à créer : (show, jour, heure_debut, heure_fin)
blocks = [
    # Lundi
    (matin, 0, "06:00", "09:00"),
    (pawol, 0, "09:00", "10:00"),
    (mizik, 0, "10:00", "13:00"),
    (rapwoche, 0, "13:00", "15:00"),
    (pale, 0, "14:00", "16:00"),
    (sport, 0, "16:00", "18:00"),
    (musique, 0, "18:00", "00:00"),
    # Mardi
    (matin, 1, "06:00", "09:00"),
    (pawol, 1, "09:00", "10:00"),
    (mizik, 1, "10:00", "14:00"),
    (sport, 1, "14:00", "16:00"),
    (rapwoche, 1, "16:00", "18:00"),
    (mizik, 1, "18:00", "20:00"),
    (musique, 1, "20:00", "00:00"),
    # Mercredi
    (matin, 2, "06:00", "09:00"),
    (pawol, 2, "09:00", "10:00"),
    (mizik, 2, "10:00", "13:00"),
    (sport, 2, "13:00", "16:00"),
    (rapwoche, 2, "18:00", "20:00"),
    (musique, 2, "20:00", "00:00"),
    # Jeudi
    (matin, 3, "06:00", "09:00"),
    (pawol, 3, "09:00", "10:00"),
    (mizik, 3, "10:00", "13:00"),
    (pale, 3, "13:00", "16:00"),
    (sport, 3, "16:00", "18:00"),
    (musique, 3, "18:00", "00:00"),
    # Vendredi
    (matin, 4, "06:00", "09:00"),
    (pawol, 4, "09:00", "10:00"),
    (rapwoche, 4, "10:00", "13:00"),
    (pale, 4, "13:00", "16:00"),
    (sport, 4, "16:00", "18:00"),
    (musique, 4, "18:00", "00:00"),
    # Samedi
    (musique, 5, "06:00", "16:00"),
    (sport, 5, "16:00", "18:00"),
    (mizik, 5, "18:00", "00:00"),
    # Dimanche
    (musique, 6, "06:00", "23:00"),
]

created = 0
for show, day, start, end in blocks:
    if not CreneauHoraire.objects.filter(
        show=show, day_of_week=day, start_time=start
    ).exists():
        CreneauHoraire.objects.create(
            show=show,
            day_of_week=day,
            start_time=start,
            end_time=end,
            is_recurring=True,
            is_active=True,
        )
        created += 1

print(f"{created} créneaux créés !")
