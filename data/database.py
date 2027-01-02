"""
database.py : la base de données MongoDB.
Ce fichier se connecte à la base, puis enregistre et lit les produits des magasins.
"""
import os
from pymongo import MongoClient

# L'adresse de la base : celle donnée par Docker, sinon celle de mon ordinateur
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27019/")

# On se connecte. Si la base ne répond pas en 5 secondes, une erreur s'affiche.
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["planificateur_repas_db"]

# La collection qui garde les menus, les recettes et les magasins déjà demandés
menus_collection = db["menus_sauvegardes"]


def creer_index():
    """Crée les index. Un index est comme un sommaire : il rend les recherches plus rapides."""
    # unique=True : deux comptes ne peuvent pas avoir le même e-mail
    db["users"].create_index("email", unique=True)
    # Pour retrouver vite un menu, une recette ou les magasins d'une ville
    menus_collection.create_index([("type", 1), ("key", 1)])
    menus_collection.create_index([("type", 1), ("city", 1)])


def get_store_collection(store_name: str):
    """Choisit la collection du magasin : une pour Carrefour, une pour Leclerc."""
    if "carrefour" in store_name.lower():
        return db["produits_carrefour"]
    return db["produits_leclerc"]


def save_products(store_name: str, products: list):
    """Enregistre les produits d'un magasin."""
    collection = get_store_collection(store_name)
    for produit in products:
        # upsert=True : le produit est mis à jour s'il existe déjà, sinon il est ajouté
        collection.update_one(
            {"nom": produit["nom"], "enseigne": store_name},
            {"$set": produit},
            upsert=True
        )


def get_store_products(store_name: str, limit: int = 200) -> list:
    """Lit les produits d'un magasin (200 au maximum, sauf si on en demande plus)."""
    collection = get_store_collection(store_name)
    # {"_id": 0} : on ne récupère pas l'identifiant créé par MongoDB, il ne sert pas ici
    return list(collection.find({"enseigne": store_name}, {"_id": 0}).limit(limit))


def count_products(store_name: str) -> int:
    """Compte les produits d'un magasin."""
    return get_store_collection(store_name).count_documents({"enseigne": store_name})
