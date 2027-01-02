# Tests et livraison automatiques (CI/CD)

À chaque changement du code, GitHub lance les tests tout seul. Si les tests réussissent sur `main`, il prépare aussi une nouvelle version de l'application.

- **CI (intégration continue) :** vérifier que le code fonctionne.
- **CD (livraison continue) :** publier l'application sous forme d'image Docker.

L'outil utilisé est **GitHub Actions**. Il est déjà intégré à GitHub : il n'y a rien à installer.

## Le chemin du code

1. J'ouvre une pull request vers `main`.
2. Les tests se lancent.
3. Si les tests sont verts, je fusionne.
4. Les tests se relancent sur `main`.
5. S'ils réussissent, l'image Docker est construite et publiée.

## Quand la chaîne se lance

| Action | Tests (CI) | Livraison (CD) |
|---|---|---|
| J'ouvre ou je modifie une pull request vers `main` | Oui | Non |
| Je fusionne dans `main` | Oui | Oui, si les tests réussissent |
| Je clique sur « Run workflow » | Non | Oui, avec l'évaluation de Gemini |

Le bouton « Run workflow » ne relance pas les tests : je vérifie d'abord qu'ils sont verts.

## La CI : vérifier le code

Fichier : `.github/workflows/ci.yml`

1. Récupérer le code.
2. Installer Python 3.12.
3. Installer les dépendances.
4. Lancer tous les tests : l'API, les données, le contrôle des menus et le suivi.

La CI devient rouge si un test échoue, ou si les tests couvrent moins de **80 %** du code.

Gemini et la base de données sont remplacés par de fausses réponses. Les tests sont donc gratuits et donnent le même résultat partout.

## La CD : livrer l'application

Fichier : `.github/workflows/cd.yml`

1. Récupérer le code, installer Python et les dépendances.
2. Évaluer Gemini, seulement si je lance la chaîne à la main.
3. Se connecter au registre d'images de GitHub.
4. Construire et publier l'image Docker.

La chaîne s'arrête au bout de 10 minutes, pour ne jamais rester bloquée.

### L'évaluation de Gemini

Le fichier `evaluation.py` demande 3 menus à Gemini. Le code vérifie ensuite les produits et le budget. Le rapport indique les menus conformes et le temps de réponse.

- **Pourquoi à la main ?** L'offre gratuite de Gemini est limitée à environ 20 demandes par jour.
- **Pourquoi pas d'entraînement ?** Gemini est déjà entraîné par Google. Je vérifie seulement la qualité de ses réponses.

Si Gemini est indisponible, le rapport note l'erreur et la livraison continue.

## Les clés utilisées

| Nom | Où elle se trouve | À quoi elle sert |
|---|---|---|
| `SECRET_KEY` | Dans `ci.yml` | Fausse clé, seulement pour les tests |
| `GOOGLE_API_KEY` | Dans les secrets de GitHub | Évaluer Gemini |
| `GITHUB_TOKEN` | Donnée automatiquement par GitHub | Publier l'image |

Aucune vraie clé n'est écrite dans le code.

## Installer la chaîne sur un autre dépôt

1. Copier le projet, avec le dossier `.github/workflows/`.
2. Sur GitHub, ouvrir Settings, puis Secrets and variables, puis Actions.
3. Ajouter le secret `GOOGLE_API_KEY`.
4. Dans `cd.yml`, remplacer le nom de l'image par le sien.

## Utiliser la chaîne

**Voir les résultats :** ouvrir l'onglet **Actions** du dépôt et cliquer sur une ligne. Chaque étape affiche si elle a réussi ou échoué.

**Lancer l'évaluation de Gemini :** onglet **Actions**, choisir « Livraison continue - Evaluation et image Docker », puis **Run workflow**. Le rapport s'affiche dans le résumé.

**Télécharger l'image publiée :**

```bash
docker pull ghcr.io/lucashenneuse/planificateur_repas_budget:latest
```

Si l'accès est refusé, se connecter d'abord avec `docker login ghcr.io`.

## Vérifier que la chaîne fonctionne

1. Créer une branche et modifier un test pour qu'il échoue.
2. Ouvrir une pull request : la CI doit devenir **rouge**.
3. Corriger le test : la CI doit devenir **verte**.
4. Fusionner : la CD doit démarrer et publier l'image.

## En cas de problème

| Problème | Solution |
|---|---|
| Un test échoue | Ouvrir l'étape en erreur, puis lancer `python -m pytest` sur son ordinateur |
| La couverture est sous 80 % | Ajouter des tests |
| Gemini est surchargé ou la limite est atteinte | Relancer l'évaluation plus tard |
| L'image n'est pas publiée | Vérifier que `cd.yml` contient `packages: write` |