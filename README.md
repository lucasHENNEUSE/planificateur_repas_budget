# Éco-Frigo

Éco-Frigo prépare vos menus de la semaine selon votre budget.

Vous choisissez un magasin, le nombre de personnes et un budget. L'application propose 2 plats par jour pendant 7 jours, avec leurs recettes.

Les produits viennent d'**Open Food Facts**, une base de données alimentaire libre et gratuite. Une intelligence artificielle, Gemini, compose les menus avec ces produits. Le code vérifie ensuite les produits et le budget.

## Installer l'application

Il faut avoir **Git** et **Docker**, et une **clé Gemini** gratuite, à créer sur [Google AI Studio](https://aistudio.google.com).

**1. Récupérer le projet**

```bash
git clone https://github.com/lucasHENNEUSE/planificateur_repas_budget.git
cd planificateur_repas_budget
```

**2. Créer un fichier `.env`** à la racine du projet, avec ces deux lignes :

```
SECRET_KEY=une_longue_phrase_secrete_de_32_caracteres_minimum
GOOGLE_API_KEY=votre_cle_gemini
```

Ce fichier contient vos secrets : ne le partagez jamais.

**3. Lancer l'application**

```bash
docker compose up --build
```

**4. Ouvrir** http://localhost:8000 dans le navigateur.

Pour arrêter l'application : `Ctrl + C`.

## Utiliser l'application

1. Créez un compte, puis connectez-vous.
2. Tapez votre ville et choisissez un magasin.
3. Indiquez le nombre de personnes et votre budget.
4. Cliquez sur « Ouvrir le frigo et générer le menu ».
5. Cliquez sur « Voir la recette » pour cuisiner un plat.

Vous pouvez ensuite **modifier vos critères** ou **générer un nouveau menu**.

## En cas de problème

| Ce que vous voyez | Ce qu'il faut faire |
|---|---|
| « SECRET_KEY manquante » | Vérifiez que le fichier `.env` existe et contient `SECRET_KEY` |
| « Gemini est indisponible » | Rien : un menu de secours s'affiche. Vous pouvez réessayer plus tard |
| La recette ne s'affiche pas | Gemini ne répond pas : réessayez plus tard |
| La génération des menus a échoué | Augmentez le budget ou changez de magasin |

## Comment ça marche

| Partie | Dossier ou fichier | Rôle |
|---|---|---|
| Interface | `templates/` | La page que vous voyez |
| API | `main.py` et `api/` | Reçoit les demandes et vérifie la connexion |
| Intelligence artificielle | `IA/` | Compose et contrôle les menus |
| Données | `data/` | Lit et enregistre dans la base MongoDB |
| Suivi | `monitoring.py` | Mesure les réussites et les échecs |

Outils principaux : Python 3.12, FastAPI, MongoDB, Open Food Facts, Gemini, MLflow et Docker.

La liste des routes de l'API est sur http://localhost:8000/docs quand l'application est lancée.

## D'où viennent les données

[Open Food Facts](https://fr.openfoodfacts.org) est une base ouverte, remplie par des bénévoles. Éco-Frigo l'utilise pour créer son catalogue de produits :

1. Vous choisissez un magasin et demandez un menu.
2. Si la base contient moins de 50 produits pour ce magasin, l'application en cherche sur Open Food Facts.
3. Elle garde le nom et le rayon de chaque produit, et ajoute un prix estimé.
4. Les produits sont enregistrés dans MongoDB et réutilisés pour les menus suivants.

Il n'y a rien à installer et aucune clé à créer. La première génération pour un magasin peut donc être plus longue.

| Source | Ce qu'elle apporte |
|---|---|
| Open Food Facts | Les produits |
| Gemini | Les magasins, les menus et les recettes |
| Le code | Les prix estimés, le contrôle du budget et le menu de secours |

Données produits : © les contributeurs d'Open Food Facts, sous licence [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).

## Pour les développeurs

**Installer l'environnement et lancer l'application sans la mettre dans Docker :**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d mongodb
python main.py
```

**Lancer les tests**, avec la mesure de couverture :

```bash
python -m pytest --cov=api --cov=IA --cov=data --cov=monitoring
```

Les tests n'utilisent pas le quota de Gemini.

**Voir le suivi de l'IA :**

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Puis ouvrir http://127.0.0.1:5000 et choisir « Eco-Frigo-RAG ».

## Éco-conception

L'application évite les calculs et les échanges inutiles :

- **Moins d'appels à l'IA :** les menus, recettes et magasins déjà demandés sont gardés dans la base et réutilisés.
- **Moins de téléchargements :** les produits d'Open Food Facts sont enregistrés, puis réutilisés pour les menus suivants.
- **Une page légère :** l'interface est une seule page, sans framework.
- **Une évaluation à la demande :** la qualité de Gemini est vérifiée seulement quand on la lance à la main.

## À savoir

- Les prix sont **estimés** par le code, car l'application ne récupère pas de prix réels sur Open Food Facts.
- Les produits sont saisis par des bénévoles : certains peuvent être incomplets ou absents de votre magasin.
- La version gratuite de Gemini est limitée à environ 20 demandes par jour.
- Les menus déjà demandés sont gardés en mémoire, pour éviter des appels inutiles à l'IA.

## En savoir plus

- [Architecture et flux de données (PDF)](docs/analyse/schemas/Architecture.pdf)
- [Choix techniques](docs/analyse/choix-techniques.md)
- [Fonctionnalités détaillées](docs/analyse/user-stories.md)
- [Documentation de Gemini](docs/ia/documentation-gemini.md)

- [Tests et livraison automatiques](docs/ci-cd.md)
- [Preuve de concept](docs/analyse/preuve-de-concept.md)