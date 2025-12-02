import csv
import random
from faker import Faker
from datetime import datetime, timedelta

fake = Faker('fr_FR')

NUM_HOTELS = 50
NUM_TYPES = 5
NUM_CLIENTS = 500
NUM_CHAMBRES = 200
NUM_RESERVATIONS = 1000
NUM_OCCUPATIONS = 1000

villes_france = [
    "Paris", "Lyon", "Marseille", "Toulouse", "Nice",
    "Nantes", "Strasbourg", "Montpellier", "Bordeaux", "Lille",
    "Rennes", "Reims", "Le Havre", "Saint-Étienne", "Toulon",
    "Grenoble", "Dijon", "Angers", "Nîmes", "Villeurbanne"
]

# HOTELS 
hotels = [
    [i, fake.company() + " Hotel", fake.street_address(), random.choice(villes_france), random.randint(1, 5)]
    for i in range(1, NUM_HOTELS+1)
]

with open('HOTELS.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['NumHo','NomHo','RueAdrHo','VilleHo','NbetoilesHo'])
    writer.writerows(hotels)

# TYPESCHAMBRE 
types_chambre = [
    [1, "Simple", 50.0],
    [2, "Double", 80.0],
    [3, "Suite", 150.0],
    [4, "Familiale", 120.0],
    [5, "Luxueuse", 200.0],
]

with open('TYPESCHAMBRE.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['NumTy','NomTy','PrixTy'])
    writer.writerows(types_chambre)

#  CHAMBRES 
chambres = []
chambre_id = 1
for hotel_id in range(1, NUM_HOTELS+1):
    nb_chambres_hotel = max(1, NUM_CHAMBRES // NUM_HOTELS)  
    for _ in range(nb_chambres_hotel):
        chambres.append([chambre_id, hotel_id, random.randint(1, NUM_TYPES)])
        chambre_id += 1

while len(chambres) < NUM_CHAMBRES:
    chambres.append([chambre_id, random.randint(1, NUM_HOTELS), random.randint(1, NUM_TYPES)])
    chambre_id += 1

# CLIENTS
clients = [
    [i, fake.last_name(), fake.first_name(), fake.street_address(), random.choice(villes_france)]
    for i in range(1, NUM_CLIENTS+1)
]

with open('CLIENTS.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['NumCl','NomCl','PrenomCl','RueAdrCl','VilleCl'])
    writer.writerows(clients)

#  RESERVATIONS
reservations = []
used_dates = set()
for i in range(1, NUM_RESERVATIONS+1):
    while True:
        date_arrivee = fake.date_time_between(start_date='-1y', end_date='+1y')
        date_str = date_arrivee.strftime("%Y-%m-%d %H:%M:%S")
        if date_str not in used_dates:
            used_dates.add(date_str)
            break
    reservations.append([
        random.randint(1, NUM_CLIENTS),
        random.randint(1, NUM_HOTELS),
        random.randint(1, NUM_TYPES),
        date_str,
        random.randint(1, 14),
        random.randint(1, 3)
    ])

with open('RESERVATIONS.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['NumCl','NumHo','NumTy','DateA','NbJours','NbChambres'])
    writer.writerows(reservations)

# OCCUPATIONS
occupations = []
used_keys = set()

while len(occupations) < NUM_OCCUPATIONS:
    res = random.choice(reservations)
    chambre = random.choice([ch for ch in chambres if ch[1] == res[1]])  # même hôtel
    
    key = (res[1], chambre[0], res[3])
    if key in used_keys:
        continue
    used_keys.add(key)
    
    date_arrivee = datetime.strptime(res[3], "%Y-%m-%d %H:%M:%S")
    date_depart = date_arrivee + timedelta(days=res[4])
    
    occupations.append([
        res[0],   # NumCl
        res[1],   # NumHo
        chambre[0], # NumCh
        res[3],  # DateA
        date_depart.strftime("%Y-%m-%d %H:%M:%S")
    ])

with open('OCCUPATIONS.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['NumCl','NumHo','NumCh','DateA','DateD'])
    writer.writerows(occupations)

print("Tous les CSV ont été générés avec succès !")
