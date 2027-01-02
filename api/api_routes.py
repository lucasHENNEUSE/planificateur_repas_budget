"""
api_routes.py : les routes de l'API.
Une route est une adresse que la page web appelle pour demander quelque chose :
créer un compte, se connecter, chercher un magasin, générer un menu, lire une recette.
"""
import time
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from data.catalogue_service import scrape_store_catalog as charger_catalogue
from data.database import db, menus_collection, count_products
from IA.rag_service import generer_menu_rag, generer_menu_secours
from IA.llm_service import obtenir_magasins_depuis_llm, rediger_recette_depuis_llm, CLOUD_AI_MODEL
from api.auth_service import get_password_hash, verify_password, create_access_token, verify_token
from monitoring import monitorer_ia_mlflow, enregistrer_alerte_securite

# Toutes les adresses de ce fichier commencent par /api
router = APIRouter(prefix="/api", tags=["Application Éco-Frigo"])

# La collection où sont rangés les comptes
users_collection = db["users"]


# ---------- Ce que la page web doit envoyer ----------
# Si une information manque ou n'est pas correcte, l'API refuse la demande.

class UserLogin(BaseModel):
    """Pour créer un compte ou se connecter."""
    email: str
    password: str


class StoreSearch(BaseModel):
    """Pour chercher les magasins d'une ville."""
    city: str


class MenuRequest(BaseModel):
    """Pour générer les menus (ge = minimum autorisé)."""
    store_name: str
    budget: float = Field(ge=1)     # au moins 1 € par personne
    adults: int = Field(ge=1)       # au moins 1 adulte
    children: int = Field(ge=0)     # 0 enfant ou plus
    nouveau: bool = False           # True si on clique sur « Générer un nouveau menu »


class RecipeRequest(BaseModel):
    """Pour lire la recette d'un plat."""
    meal_name: str
    prix_par_personne: float
    adults: int = Field(ge=1)
    children: int = Field(ge=0)


# ---------- Les comptes ----------

@router.post("/register")
def register_user(data: UserLogin):
    """Crée un compte."""
    # On enlève les espaces et les majuscules de l'e-mail
    email = data.email.strip().lower()

    if not email or len(data.password) < 6:
        return {"status": "error", "details": "Email invalide ou mot de passe trop court (min 6 caractères)."}

    # Un e-mail ne peut servir qu'à un seul compte
    if users_collection.find_one({"email": email}):
        return {"status": "error", "details": "Cet utilisateur existe déjà."}

    # On enregistre l'empreinte du mot de passe, jamais le mot de passe
    users_collection.insert_one({"email": email, "password": get_password_hash(data.password)})
    return {"status": "success", "details": "Compte créé avec succès."}


@router.post("/login")
def login_user(data: UserLogin):
    """Connecte l'utilisateur et lui donne un jeton valable 2 heures."""
    email = data.email.strip().lower()
    user = users_collection.find_one({"email": email})

    # Même message dans les deux cas : on ne dit pas si c'est l'e-mail ou le mot de passe qui est faux
    if not user or not verify_password(data.password, user["password"]):
        return {"status": "error", "details": "Identifiants incorrects."}

    return {"status": "success", "token": create_access_token({"sub": email}), "email": email}


# ---------- Les magasins ----------
# Depends(verify_token) : il faut être connecté pour utiliser la route.

@router.post("/get-stores")
def get_stores(data: StoreSearch, current_user: dict = Depends(verify_token)):
    """Cherche les magasins E.Leclerc et Carrefour d'une ville."""
    city = data.city.strip()
    if not city:
        return {"status": "error", "stores": []}

    # Si la ville a déjà été cherchée, on reprend le résultat enregistré
    cached = menus_collection.find_one({"type": "stores_cache", "city": city.lower()})
    if cached:
        return {"status": "success", "stores": cached["stores"]}

    # Sinon on demande à Gemini, et on garde seulement les Leclerc et les Carrefour
    stores = []
    for magasin in obtenir_magasins_depuis_llm(city):
        nom = magasin.get("nom", "").lower()
        if "leclerc" in nom or "carrefour" in nom:
            stores.append(magasin)

    # Gemini n'a rien trouvé : on propose les deux enseignes par défaut
    if not stores:
        stores = [
            {"nom": "E.Leclerc", "adresse": f"Zone commerciale, {city}"},
            {"nom": "Carrefour", "adresse": f"Centre, {city}"}
        ]

    # On enregistre le résultat pour la prochaine fois
    menus_collection.update_one(
        {"type": "stores_cache", "city": city.lower()},
        {"$set": {"stores": stores}},
        upsert=True
    )
    return {"status": "success", "stores": stores}


# ---------- Les menus ----------

@router.post("/generate-menus")
def generate_menus(data: MenuRequest, current_user: dict = Depends(verify_token)):
    """Génère les menus de la semaine. Si Gemini échoue, un menu de secours est composé."""
    email = current_user["sub"]
    personnes = data.adults + data.children

    # 1. On note la demande dans le journal
    enregistrer_alerte_securite(email, f"Demande de génération de menu pour {data.store_name}")

    # 2. S'il y a trop peu de produits pour ce magasin, on en charge
    if count_products(data.store_name) < 50:
        charger_catalogue(data.store_name)

    # 3. On demande les menus à Gemini, en mesurant le temps
    debut = time.time()
    secours = False
    try:
        menus, essais = generer_menu_rag(data.store_name, data.budget, personnes, data.nouveau)
        monitorer_ia_mlflow(data.store_name, data.budget, time.time() - debut, succes=True,
                            personnes=personnes, modele=CLOUD_AI_MODEL, essais=essais)
    except Exception as erreur:
        # 4. Gemini a échoué : on note l'échec, puis on compose un menu sans lui
        monitorer_ia_mlflow(data.store_name, data.budget, time.time() - debut, succes=False,
                            personnes=personnes, modele=CLOUD_AI_MODEL, erreur=str(erreur))
        enregistrer_alerte_securite(email, f"Échec de la génération : {erreur}")
        try:
            menus = generer_menu_secours(data.store_name, data.budget)
            secours = True
        except ValueError:
            # Aucun produit ne rentre dans le budget : aucun menu possible
            return {"status": "error", "message": f"Erreur lors de la génération : {erreur}"}

    # secours = True : la page affiche un avertissement sur les prix
    return {"status": "success", "menus": menus, "secours": secours}


# ---------- Les recettes ----------

@router.post("/get-recipe")
def get_recipe(data: RecipeRequest, current_user: dict = Depends(verify_token)):
    """Donne les ingrédients et les étapes d'un plat."""
    personnes = data.adults + data.children

    # Si la recette a déjà été demandée, on la reprend dans la base
    cle = f"recipe_v2_{data.meal_name.lower().strip()}_p{personnes}"
    cached = menus_collection.find_one({"type": "recipe_cache", "key": cle})

    if cached:
        recette = cached["recipe"]
    else:
        # Sinon on la demande à Gemini
        try:
            recette = rediger_recette_depuis_llm(data.meal_name, personnes)
        except RuntimeError as erreur:
            return {"status": "error", "message": str(erreur)}
        if not recette:
            return {"status": "error", "message": "Recette indisponible (IA injoignable ou quota atteint)."}

        # On enregistre la recette pour la prochaine fois
        menus_collection.update_one(
            {"type": "recipe_cache", "key": cle},
            {"$set": {"recipe": recette}},
            upsert=True
        )

    # On ajoute le prix pour une personne et pour tout le foyer
    recette["prix_par_personne"] = round(data.prix_par_personne, 2)
    recette["prix_total"] = round(data.prix_par_personne * personnes, 2)
    return {"status": "success", "recipe": recette}
