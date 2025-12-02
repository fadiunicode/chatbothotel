import sqlite3

conn = sqlite3.connect("hotels.db")
cursor = conn.cursor()

# Vérifie tous les hôtels à Paris avec 4 ou 5 étoiles
cursor.execute("""
SELECT NomHo, NbetoilesHo
FROM HOTELS
WHERE LOWER(VilleHo) = 'paris' AND NbetoilesHo >= 4
""")

hotels = cursor.fetchall()
conn.close()

if hotels:
    print("Hôtels à Paris avec 4 ou 5 étoiles :")
    for h in hotels:
        print(f"{h[0]} - {h[1]} étoiles")
else:
    print("Aucun hôtel à Paris avec 4 ou 5 étoiles trouvé.")
