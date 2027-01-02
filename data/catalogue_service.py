"""
catalogue_service.py : le chargement des produits.
Ce fichier cherche des produits sur Open Food Facts, une base alimentaire libre
et gratuite, puis les enregistre dans MongoDB.
"""
import requests
from data.database import save_products, count_products

# L'adresse de recherche d'Open Food Facts
URL = "https://world.openfoodfacts.org/cgi/search.pl"

# On se présente à Open Food Facts, comme il le demande
HEADERS = {"User-Agent": "EcoFrigoApp/1.0 - Projet Etudiant"}


def chercher_produits(parametres, store_name):
    """Fait une recherche sur Open Food Facts et retourne les produits trouvés."""
    try:
        reponse = requests.get(f"{URL}?{parametres}", headers=HEADERS, timeout=8)
        resultats = reponse.json().get("products", [])
    except Exception as erreur:
        # Le site ne répond pas : on continue sans ces produits
        print(f"Erreur Open Food Facts : {erreur}")
        return []

    produits = []
    for item in resultats:
        # On prend le nom français, ou le nom d'origine s'il n'existe pas
        nom = item.get("product_name_fr") or item.get("product_name")
        # On ignore les produits sans nom ou avec un nom trop court
        if nom and len(nom) > 2:
            produits.append({
                "nom": nom.strip(),
                # Prix estimé entre 1,50 € et 3 €, calculé avec la longueur du nom
                "prix": 1.5 + (len(nom) % 4) * 0.5,
                # Le rayon est la première catégorie du produit
                "rayon": (item.get("categories") or "Épicerie").split(",")[0].strip(),
                "enseigne": store_name
            })
    return produits


def scrape_store_catalog(store_name):
    """Remplit la base avec les produits d'un magasin."""
    # Il y a déjà assez de produits : rien à faire
    if count_products(store_name) >= 400:
        return

    enseigne = "carrefour" if "carrefour" in store_name.lower() else "leclerc"
    produits = []

    # Plan A : on cherche les produits vendus dans cette enseigne (3 pages)
    for page in (1, 2, 3):
        produits += chercher_produits(
            f"action=process&tagtype_0=stores&tag_contains_0=contains&tag_0={enseigne}&json=true&page_size=150&page={page}",
            store_name
        )

    # Plan B : s'il y a trop peu de produits, on cherche avec des mots simples
    if len(produits) < 50:
        for mot in ("france", "bio", "légumes", "viande"):
            produits += chercher_produits(
                f"search_terms={mot}&search_simple=1&action=process&json=1&page_size=150",
                store_name
            )

    save_products(store_name, produits)
    print(f"{len(produits)} produits enregistrés pour {store_name}.")
