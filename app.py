from flask import Flask, render_template, request, jsonify
import sqlite3
import re
import os
from dotenv import load_dotenv
import json
import google.generativeai as genai


load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

try:
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel("models/gemini-2.0-flash")
    response = model.generate_content("test")
    GEMINI_AVAILABLE = True
    print(" Gemini fonctionne !")
except Exception as e:
    GEMINI_AVAILABLE = False
    print(" Gemini non disponible :", e)

app = Flask(__name__)

def extract_criteria_intelligent(message):
   
    if GEMINI_AVAILABLE:
        try:
            return extract_criteria_with_gemini(message)
        except Exception as e:
            print(f" Erreur Gemini extraction: {e}")
            return extract_criteria__manuel(message)
    else:
        return extract_criteria__manuel(message)

def extract_criteria_with_gemini(message):
    """
    Utilise le modèle Gemini pour comprendre un message utilisateur
    avec des fautes et en extraire les critères en JSON.
    """
    prompt = f"""
    Tu es un assistant qui comprend les messages avec des fautes d'orthographe.
    Extrait les critères de recherche d'hôtel depuis ce message, même s'il contient des erreurs.

    Message utilisateur : "{message}"

    Règles :
    - Ville : Corrige les fautes et renvoie le nom officiel.
    - Prix maximum : Extrait le budget (même avec "balles" ou "euros").
    - Étoiles minimum : Comprend les variantes de "étoiles" ou "etoile".

    Réponds uniquement en JSON :
    {{
      "city": "nom_ville" ou null,
      "max_price": nombre ou null,
      "min_stars": nombre ou null
    }}
    """

    model = genai.GenerativeModel("models/gemini-2.5-flash")
    response = model.generate_content(prompt)

    response_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    criteria = json.loads(response_text)

    city = criteria.get("city")
    price = criteria.get("max_price")
    stars = criteria.get("min_stars")
    stars_operator = ">=" if stars else None

    print(f"Extraction Gemini - Ville: {city}, Prix: {price}, Étoiles: {stars}")
    return city, price, stars, stars_operator


def extract_criteria__manuel(message):
   
    message_lower = message.lower()

    cities_variations = {
        'Paris': ['paris', 'pari', 'parie', 'parys'],
        'Lyon': ['lyon', 'lion', 'lyonn', 'lyonnes'],
        'Nice': ['nice', 'niice', 'nisse', 'niçe'],
        'Marseille': ['marseille', 'marsaille', 'marseil', 'marceille', 'mrs'],
        'Toulouse': ['toulouse', 'toulouze', 'toulous', 'toulouz']
    }

    city = None
    for correct_city, variations in cities_variations.items():
        if any(variation in message_lower for variation in variations):
            city = correct_city
            break

    stars_patterns = [
        r'(?:plus de|au moins|min)\s*(\d+)\s*(?:étoiles?|etoiles?|etoile|etoi)',
        r'(\d+)\s*(?:étoiles?|etoiles?)\s*(?:ou plus|\+)',
        r'(?:étoiles?|etoiles?)\s*(?:de|:)?\s*(\d+)',
        r'(\d+)\s*\*'
    ]
    stars = None
    stars_operator = ">="
    for pattern in stars_patterns:
        match = re.search(pattern, message_lower)
        if match:
            stars = int(match.group(1))
            break

    price_patterns = [
        r'(?:moins de|max|jusqu\'à)\s*(\d+)\s*(?:€|euros?|balles?)',
        r'(\d+)\s*(?:€|euros?)\s*(?:max|ou moins)',
        r'budget\s*(?:de|:)?\s*(\d+)',
        r'(\d+)\s*(?:€|euros?)',
    ]
    price = None
    for pattern in price_patterns:
        match = re.search(pattern, message_lower)
        if match:
            price = float(match.group(1))
            break

    print(f"Extraction manuelle - Ville: {city}, Prix: {price}, Étoiles: {stars}")
    return city, price, stars, stars_operator

def get_hotels_from_db(city=None, price=None, stars=None, stars_operator=None):
   
    try:
        conn = sqlite3.connect("hotels.db")
        cursor = conn.cursor()

        query = """
        SELECT h.NomHo, h.VilleHo, h.NbetoilesHo, t.PrixTy
        FROM HOTELS h
        JOIN CHAMBRES c ON h.NumHo = c.NumHo
        JOIN TYPESCHAMBRE t ON c.NumTy = t.NumTy
        WHERE 1=1
        """
        params = []

        if city:
            query += " AND lower(h.VilleHo) = ?"
            params.append(city.lower())
        if stars:
            query += f" AND h.NbetoilesHo {stars_operator} ?"
            params.append(stars)
        if price:
            query += " AND t.PrixTy <= ?"
            params.append(price)

        query += """
        AND h.NumHo NOT IN (
            SELECT o.NumHo
            FROM OCCUPATIONS o
            WHERE DATE('now') BETWEEN DATE(o.DateA) AND DATE(o.DateD)
            GROUP BY o.NumHo
            HAVING COUNT(o.NumCh) = (
                SELECT COUNT(*) FROM CHAMBRES c2 WHERE c2.NumHo = o.NumHo
            )
        )
        GROUP BY h.NumHo
        ORDER BY h.NbetoilesHo DESC, t.PrixTy ASC
        """

        cursor.execute(query, params)
        hotels = cursor.fetchall()
        conn.close()

        print(f"{len(hotels)} hôtels disponibles trouvés.")
        return hotels

    except Exception as e:
        print(f" Erreur base de données: {e}")
        return []

def format_response_intelligent(user_message, city, price, stars, hotels):
  
    if GEMINI_AVAILABLE:
        try:
            return format_response_with_gemini(user_message, city, price, stars, hotels)
        except Exception as e:
            print(f" Erreur Gemini reformulation: {e}")
            return format_response_simple(city, price, stars, hotels)
    else:
        return format_response_simple(city, price, stars, hotels)

def format_response_with_gemini(user_message, city, price, stars, hotels):
    
    model = genai.GenerativeModel("models/gemini-2.5-flash")

    if not hotels:
        hotels_info = "Aucun hôtel trouvé"
    else:
        hotels_list = [f"{h[0]} ({h[2]}★ - {h[3]}€)" for h in hotels[:5]]
        hotels_info = ", ".join(hotels_list)

    prompt = f"""
    Tu es un assistant de réservation d'hôtel poli et professionnel.
    L'utilisateur a écrit : "{user_message}"

    Tu as compris :
    - Ville : {city or 'Non précisée'}
    - Budget : {price or 'Non précisé'}
    - Étoiles : {stars or 'Non précisées'}

    Résultats trouvés : {hotels_info}

    Réponds naturellement en français, en 2 phrases maximum, avec un ton engageant.
    """

    response = model.generate_content(prompt)
    return response.text.strip()

def format_response_simple(city, price, stars, hotels):
    
    if not hotels:
        return "Je n'ai trouvé aucun hôtel correspondant à vos critères. Souhaitez-vous élargir votre recherche ?"

    criteria_parts = []
    if city:
        criteria_parts.append(f"à {city}")
    if price:
        criteria_parts.append(f"moins de {price}€")
    if stars:
        criteria_parts.append(f"{stars} étoiles ou plus")

    criteria_text = " avec ".join(criteria_parts) if criteria_parts else "correspondant à vos critères"

    hotel_descriptions = []
    for i, hotel in enumerate(hotels[:3], 1):
        name, city_hotel, stars_hotel, price_hotel = hotel
        hotel_descriptions.append(f"{i}. {name} ({stars_hotel}★ - {price_hotel}€)")

    hotels_text = "\n".join(hotel_descriptions)
    additional_info = f"\n\nEt {len(hotels) - 3} autres hôtels disponibles !" if len(hotels) > 3 else ""

    return f"J'ai trouvé {len(hotels)} hôtels {criteria_text} :\n\n{hotels_text}{additional_info}\n\nQuel hôtel vous intéresse ?"

@app.route('/')
def index():
    return render_template('chat.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '').strip()
    
    if not user_message:
        return jsonify({'response': "Bonjour ! Je peux vous aider à trouver un hôtel. Où souhaitez-vous séjourner ?"})

    print(f" Message reçu : {user_message}")

    try:
        city, price, stars, stars_operator = extract_criteria_intelligent(user_message)
        hotels = get_hotels_from_db(city, price, stars, stars_operator)
        response_text = format_response_intelligent(user_message, city, price, stars, hotels)
        return jsonify({'response': response_text})
    except Exception as e:
        print(f" Erreur générale : {e}")
        return jsonify({'response': "Désolé, une erreur s'est produite. Pouvez-vous reformuler votre demande ?"})


if __name__ == '__main__':
    print("Démarrage de l'application Flask...")
    print(f"Statut Gemini: {' Disponible' if GEMINI_AVAILABLE else ' Non disponible'}")
    print("Gemini gère maintenant les fautes d'orthographe !")
    app.run(debug=True, host='0.0.0.0', port=5000)
