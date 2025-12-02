import sqlite3
import pandas as pd
import os

db_path = "hotels.db"

#  Supprimer la base existante pour repartir propre
if os.path.exists(db_path):
    os.remove(db_path)

#  Création de la base et des tables
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON;")

cursor.execute("""
CREATE TABLE HOTELS (
    NumHo INT PRIMARY KEY NOT NULL,
    NomHo VARCHAR(50) NOT NULL,
    RueAdrHo VARCHAR(50) NOT NULL,
    VilleHo VARCHAR(50) NOT NULL,
    NbetoilesHo INT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE TYPESCHAMBRE(
    NumTy INT PRIMARY KEY NOT NULL,
    NomTy VARCHAR(50) NOT NULL,
    PrixTy REAL CHECK (PrixTy>0) NOT NULL
);
""")

cursor.execute("""
CREATE TABLE CHAMBRES(
    NumCh INT NOT NULL,
    NumHO INT NOT NULL,
    NumTy INT NOT NULL,
    PRIMARY KEY (NumCh, NumHo),
    CONSTRAINT fk_Numho FOREIGN KEY (NumHo)
        REFERENCES HOTELS(NumHo)
);
""")

cursor.execute("""
CREATE TABLE CLIENTS(
    NumCl INT PRIMARY KEY NOT NULL,
    NomCl VARCHAR(50) NOT NULL,
    PrenomCl VARCHAR(50) NOT NULL,
    RueAdrCl VARCHAR(50) NOT NULL,
    VilleCl VARCHAR(50) NOT NULL
);
""")

cursor.execute("""
CREATE TABLE RESERVATIONS(
    NumCl INT NOT NULL,
    NumHo INT NOT NULL,
    NumTy INT NOT NULL,
    DateA TIMESTAMP NOT NULL UNIQUE,
    NbJours INT NOT NULL,
    NbChambres INT NOT NULL,
    PRIMARY KEY (NumCl, NumHo, NumTy, DateA),
    CONSTRAINT fk_Cl FOREIGN KEY (NumCl) REFERENCES CLIENTS(NumCl),
    CONSTRAINT fk_Ho FOREIGN KEY (NumHo) REFERENCES HOTELS(NumHo),
    CONSTRAINT fk_Ty FOREIGN KEY (NumTy) REFERENCES TYPESCHAMBRE(NumTy)
);
""")

cursor.execute("""
CREATE TABLE OCCUPATIONS(
    NumCl INT NOT NULL,
    NumHo INT NOT NULL,
    NumCh INT NOT NULL,
    DateA TIMESTAMP NOT NULL,
    DateD TIMESTAMP NOT NULL,
    PRIMARY KEY (NumHo, NumCh, DateA),
    CONSTRAINT fk_Cl_ocp FOREIGN KEY (NumCl) REFERENCES CLIENTS(NumCl),
    CONSTRAINT fk_Ho_ocp FOREIGN KEY (NumHo) REFERENCES HOTELS(NumHo),
    CONSTRAINT fk_Ch_ocp FOREIGN KEY (NumCh, NumHo) REFERENCES CHAMBRES(NumCh, NumHo),
    CONSTRAINT fk_dateA_ocp FOREIGN KEY (DateA) REFERENCES RESERVATIONS(DateA)
);
""")

conn.commit()
conn.close()

#  Fonction pour insérer les CSV
def insert_data_from_csv(db_path, csv_path, table_name):
    df = pd.read_csv(csv_path)
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists='append', index=False)
    conn.close()

#  Import des CSV dans la base
csv_files = ['HOTELS.csv', 'TYPESCHAMBRE.csv', 'CHAMBRES.csv',
             'CLIENTS.csv', 'RESERVATIONS.csv', 'OCCUPATIONS.csv']

for csv_file in csv_files:
    table_name = os.path.splitext(csv_file)[0]
    insert_data_from_csv(db_path, csv_file, table_name)

print("Base SQLite créée et CSV insérés avec succès !")
