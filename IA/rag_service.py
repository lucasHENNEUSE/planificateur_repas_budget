"""
rag_service.py : la création des menus de la semaine.
Cette méthode s'appelle le RAG. Elle se fait en 3 étapes :
1. RÉCUPÉRER : on prend des produits du magasin dans la base.
2. GÉNÉRER   : Gemini compose des plats avec ces produits.
3. CONTRÔLER : le code vérifie les produits et calcule les prix.
Si Gemini ne répond pas, le code compose lui-même un menu de secours.
"""
import random
from data.database import menus_collection, get_store_products
from IA.llm_service import appeler_gemini_json

# Les 7 jours du menu
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

# Mots qui écartent un produit (desserts, boissons, snacks, condiments...)
MOTS_EXCLUS = [
    "yaourt", "chocolat", "biscuit", "bonbon", "glace", "sucre", "confiture",
    "gâteau", "dessert", "lait", "boisson", "céréales", "compote", "crème",
    "café", "thé", "jus", "soda", "cacao", "barre", "viennoiserie", "brioche",
    "miel", "nutella", "caramel", "coca", "eau", "sirop", "chips", "apéro",
    "apéritif", "cacahuète", "pistache", "amande", "noix", "sauce", "ketchup",
    "mayo", "moutarde", "tartinable", "tapenade", "crostini", "toast", "snack",
    "chewing", "sucette", "sablé", "tartelette", "gaufre", "crêpe", "confit",
    "pâté", "rillettes", "saucisson", "chorizo", "pétillant", "infusion",
    "vinaigrette", "vinaigre", "huile", "beurre", "margarine", "mayonnaise"
]

# Mots qui reconnaissent un plat principal (viande, poisson, oeufs...)
MOTS_PLATS = [
    "poulet", "boeuf", "porc", "poisson", "saumon", "thon", "colin", "jambon",
    "dinde", "tofu", "oeuf", "steak", "haché", "saucisse", "filet", "viande",
    "escalope", "cabillaud", "crevette", "canard", "veau", "agneau", "rôti",
    "pavé", "merguez", "chipolata", "cordon bleu", "nuggets", "seitan", "tempeh",
    "hoki", "lieu", "églefin", "sardine", "maquereau", "burger", "pizza", "quiche"
]

# Mots qui reconnaissent un accompagnement (légumes, féculents)
MOTS_ACCOMPAGNEMENTS = [
    "pâte", "riz", "pomme de terre", "semoule", "lentille", "tomate", "carotte",
    "courgette", "haricot", "petit pois", "brocoli", "salade", "légume",
    "champignon", "purée", "frite", "blé", "quinoa", "spaghetti", "macaroni",
    "ebly", "boulgour", "pois chiche", "flageolet", "poireau", "aubergine", "chou",
    "épinard", "navet", "potiron", "butternut", "penne", "coquillette", "tagliatelle"
]


def contient_un_mot(nom, mots):
    """Dit si le nom du produit contient un des mots de la liste."""
    return any(mot in nom for mot in mots)


def recuperer_produits(store_name, budget):
    """Choisit au hasard 20 plats principaux et 20 accompagnements du magasin."""
    plats, accompagnements = [], []

    for produit in get_store_products(store_name, limit=800):
        nom = produit["nom"].lower()

        # Un repas = 2 produits. Si chacun coûte moins de la moitié du budget,
        # le repas ne peut pas dépasser le budget.
        if produit["prix"] > budget / 2 or contient_un_mot(nom, MOTS_EXCLUS):
            continue

        # On range le produit dans la bonne liste
        if contient_un_mot(nom, MOTS_PLATS):
            plats.append(produit)
        elif contient_un_mot(nom, MOTS_ACCOMPAGNEMENTS):
            accompagnements.append(produit)

    if not plats or not accompagnements:
        raise ValueError("Pas assez de produits à ce prix dans ce magasin : augmentez le budget.")

    # On mélange pour ne pas avoir toujours les mêmes menus
    random.shuffle(plats)
    random.shuffle(accompagnements)
    return plats[:20], accompagnements[:20]


def construire_prompt(plats, accompagnements, budget, total_people, remarques=""):
    """Écrit la consigne donnée à Gemini : les produits disponibles + les règles."""
    # Une ligne par produit, avec son prix
    liste_plats = "\n".join(f"- {p['nom']} : {p['prix']:.2f} €" for p in plats)
    liste_acc = "\n".join(f"- {p['nom']} : {p['prix']:.2f} €" for p in accompagnements)
    return f"""Tu composes les repas de la semaine pour {total_people} personnes.
Budget maximum : {budget:.2f} € par personne et par plat.

PRODUITS DISPONIBLES (nom exact : prix par personne)
Plats principaux :
{liste_plats}
Accompagnements :
{liste_acc}

Propose 2 plats différents pour chaque jour, de Lundi à Dimanche.
RÈGLES :
1. Chaque plat utilise exactement 2 produits de la liste : un plat principal et un accompagnement, avec leur nom exact. N'invente aucun produit.
2. Le nom du plat est un vrai nom de plat français (ex : "Poulet rôti, riz et carottes"), pas un nom de produit.
3. Réponds uniquement en JSON, de cette forme :
{{"Lundi": [{{"nom": "...", "produits": ["nom exact", "nom exact"]}}, {{"nom": "...", "produits": ["nom exact", "nom exact"]}}], "Mardi": [...]}}
{remarques}"""


def verifier_menu(menu_ia, catalogue, budget):
    """
    Contrôle le menu composé par Gemini.
    Retourne le menu avec les prix calculés, et la liste des problèmes trouvés.
    """
    menu, problemes = {}, []

    for jour in JOURS:
        menu[jour] = []
        for numero, plat in enumerate(menu_ia[jour], start=1):
            # On additionne le prix de chaque produit du plat
            prix = 0
            for nom_produit in plat["produits"]:
                produit = catalogue.get(nom_produit.strip().lower())
                if produit:
                    prix += produit["prix"]
                else:
                    # Gemini a inventé un produit
                    problemes.append(f"{jour} : le produit « {nom_produit} » n'est pas dans la liste")

            if prix > budget:
                problemes.append(f"{jour} : le plat « {plat['nom']} » coûte {prix:.2f} €, au-dessus du budget")

            menu[jour].append({
                "option": numero,
                "nom": plat["nom"],
                "prix_par_personne": round(prix, 2),
                "ingredients": plat["produits"]
            })
    return menu, problemes


def generer_menu_rag(store_name, budget, total_people, nouveau=False):
    """
    Crée le menu de la semaine avec Gemini.
    Retourne le menu et le nombre d'essais (0 si le menu était déjà enregistré).
    """
    # Le nom sous lequel le menu est enregistré : magasin, budget et nombre de personnes
    cle = f"menu_v2_{store_name.lower().replace(' ', '_')}_b{budget}_p{total_people}"

    # Si ce menu existe déjà, on le reprend, sauf si l'utilisateur en veut un nouveau
    if not nouveau:
        en_cache = menus_collection.find_one({"type": "menu_cache", "key": cle})
        if en_cache:
            return en_cache["menus"], 0

    # 1. RÉCUPÉRER les produits, et les ranger par nom pour les retrouver facilement
    plats, accompagnements = recuperer_produits(store_name, budget)
    catalogue = {p["nom"].strip().lower(): p for p in plats + accompagnements}

    # Gemini a droit à 2 essais : le deuxième sert à corriger ses erreurs
    remarques = ""
    for essai in (1, 2):
        # 2. GÉNÉRER : si Gemini est surchargé, on n'insiste pas (essais_max=1),
        # car le menu de secours prend le relais
        prompt = construire_prompt(plats, accompagnements, budget, total_people, remarques)
        reponse = appeler_gemini_json(prompt, essais_max=1)
        if not reponse:
            raise RuntimeError("Gemini n'a pas répondu.")

        # 3. CONTRÔLER : s'il n'y a pas de problème, on enregistre le menu
        menu, problemes = verifier_menu(reponse, catalogue, budget)
        if not problemes:
            menus_collection.update_one(
                {"type": "menu_cache", "key": cle},
                {"$set": {"menus": menu, "enseigne": store_name}},
                upsert=True
            )
            return menu, essai

        # Sinon, on dit à Gemini ce qu'il doit corriger
        remarques = "Ta réponse précédente contenait des erreurs, corrige-les :\n- " + "\n- ".join(problemes)

    raise ValueError("Menu refusé après correction : " + " ; ".join(problemes[:3]))


def generer_menu_secours(store_name, budget):
    """Compose le menu de la semaine sans Gemini, avec les produits de la base."""
    plats, accompagnements = recuperer_produits(store_name, budget)

    menu = {}
    numero = 0
    for jour in JOURS:
        menu[jour] = []
        for option in (1, 2):
            # Le signe % fait revenir au début de la liste quand on arrive à la fin
            plat = plats[numero % len(plats)]
            accompagnement = accompagnements[numero % len(accompagnements)]
            menu[jour].append({
                "option": option,
                "nom": f"{plat['nom']} et {accompagnement['nom']}",
                "prix_par_personne": round(plat["prix"] + accompagnement["prix"], 2),
                "ingredients": [plat["nom"], accompagnement["nom"]]
            })
            numero += 1
    return menu
