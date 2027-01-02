"""
llm_service.py : la communication avec Gemini, l'intelligence artificielle de Google.
C'est le seul fichier qui parle à Gemini. Il lui envoie une consigne (un « prompt »)
et récupère sa réponse.
"""
import os
import json
import time
from google import genai
from google.genai import types

# Le modèle de Gemini utilisé
CLOUD_AI_MODEL = "gemini-3.8-flash"

# La connexion à Gemini, avec la clé du fichier .env
# On attend une réponse 30 secondes au maximum (30000 millisecondes)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
gemini_client = None
if GOOGLE_API_KEY:
    gemini_client = genai.Client(api_key=GOOGLE_API_KEY, http_options=types.HttpOptions(timeout=30000))


def expliquer_erreur(erreur):
    """Transforme l'erreur de Gemini en phrase facile à comprendre."""
    if "429" in erreur:
        return "Limite d'utilisation de Gemini atteinte, réessaie plus tard."
    if "503" in erreur:
        return "Gemini est surchargé, réessaie dans un instant."
    if "API key" in erreur:
        return "Clé API Gemini invalide, contacte l'administrateur."
    return "Gemini a renvoyé une erreur."


def appeler_gemini_json(prompt, essais_max=3):
    """
    Envoie une consigne à Gemini et retourne sa réponse.
    Si Gemini est surchargé, on réessaie (3 essais au total, sauf si on demande moins).
    """
    # Sans clé, on ne peut pas appeler Gemini
    if not gemini_client:
        print("Erreur : clé Gemini non trouvée.")
        return None

    for essai in range(essais_max):
        try:
            # On demande une réponse en JSON, un format que le code sait lire
            reponse = gemini_client.models.generate_content(
                model=CLOUD_AI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            return json.loads(reponse.text)
        except Exception as e:
            erreur = str(e)
            print(f"Erreur de Gemini : {erreur}")
            # 503 = Gemini est surchargé. Pour les autres erreurs, réessayer ne sert à rien.
            if "503" not in erreur:
                break
            time.sleep(3)

    # Aucun essai n'a réussi : on signale l'erreur
    raise RuntimeError(expliquer_erreur(erreur))


def obtenir_magasins_depuis_llm(city):
    """Demande à Gemini les magasins d'une ville. Retourne une liste vide s'il échoue."""
    prompt = f"""
Trouve 2 à 4 supermarchés réels situés dans la ville de {city}.
RÈGLES STRICTES :
1. Limite-toi EXCLUSIVEMENT aux enseignes "E.Leclerc" et "Carrefour".
2. Réponds STRICTEMENT sous format JSON valide (tableau d'objets avec clés 'nom' et 'adresse').
3. Aucun texte avant ou après.
"""
    try:
        magasins = appeler_gemini_json(prompt)
    except RuntimeError:
        return []
    # On accepte seulement une liste de magasins
    return magasins if isinstance(magasins, list) else []


def rediger_recette_depuis_llm(meal_name, total_people):
    """Demande à Gemini les ingrédients et les étapes d'un plat."""
    prompt = f"""Rédige une recette simple et réaliste, en français, pour : "{meal_name}", pour {total_people} personnes.
Donne des quantités réalistes et 4 à 7 étapes claires (avec temps et températures de cuisson).
Réponds uniquement en JSON, de cette forme :
{{"ingredients": ["800 g de filet de poulet", "300 g de riz"], "etapes": ["Préchauffer le four à 200 °C.", "Cuire le riz 12 minutes."]}}"""
    return appeler_gemini_json(prompt)
