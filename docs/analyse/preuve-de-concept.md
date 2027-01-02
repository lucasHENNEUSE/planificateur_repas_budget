# Preuve de concept d'Éco-Frigo

**Date :** 2 janvier 2027

Une preuve de concept est une première version qui sert à répondre à une question avant d'aller plus loin.

**Ma question :** une intelligence artificielle peut-elle composer des menus de la semaine qui respectent un budget ?

**Ma réponse :** oui, si le code contrôle l'IA et prend le relais quand elle est en panne.

## Ce que j'ai construit

Une application web qui permet de :

1. se connecter ;
2. choisir un magasin, un nombre de personnes et un budget ;
3. recevoir 7 jours de menus, avec 2 plats par jour ;
4. lire la recette d'un plat.

| Élément | Son rôle |
|---|---|
| Open Food Facts | Fournit les produits |
| Gemini | Trouve les magasins, compose les menus et rédige les recettes |
| Le code | Estime les prix, vérifie le budget et compose un menu de secours |
| MongoDB | Garde les produits, les menus et les recettes |

## Où l'essayer

Le projet n'a pas de budget pour un hébergement en ligne. L'environnement de pré-production est donc sur mon ordinateur, avec Docker : l'application et la base de données tournent dans deux conteneurs séparés.

```bash
docker compose up --build
```

L'application s'ouvre sur http://localhost:8000. L'installation complète est expliquée dans le [README](../../README.md).

## Mon essai en pré-production

Essai du 2 janvier 2027, avec un budget de 4 € pour 3 personnes :

| Action | Résultat |
|---|---|
| Lancer l'application avec Docker | Elle démarre sans erreur |
| Me connecter et chercher des magasins | Réussi |
| Demander un menu déjà généré | Réponse immédiate, grâce au cache |
| Demander un nouveau menu | Gemini était surchargé : échec après 61 secondes, puis menu de secours |

Cette panne n'était pas prévue. Elle a permis de vérifier le menu de secours en conditions réelles.

## Ce que j'ai constaté

| Question | Résultat | Constat |
|---|---|---|
| Le budget est-il respecté ? | **Oui** | Le code calcule lui-même le prix de chaque plat |
| Les produits viennent-ils de la base ? | **Oui** | Un produit inventé par l'IA est refusé |
| L'IA compose-t-elle de bons menus ? | **Oui, quand elle répond** | En novembre, 2 menus conformes sur 3 à chacune des 3 évaluations. Les échecs venaient de la surcharge de Gemini |
| L'IA est-elle toujours disponible ? | **Non** | Du 20 au 31 décembre, 10 générations sur 12 ont échoué avant la correction |
| L'utilisateur reçoit-il un menu si l'IA est en panne ? | **Oui, dans la plupart des cas** | Il faut des produits en base et un budget suffisant |
| Le menu de secours arrive-t-il vite ? | **Pas assez** | 61 secondes pendant mon essai |
| Les prix sont-ils réels ? | **Non** | Ils sont estimés par le code |
| Le projet est-il gratuit ? | **Oui** | Dans la limite d'environ 20 demandes à Gemini par jour |

Ces mesures sont peu nombreuses. Elles suffisent pour décider de la suite, pas pour garantir la qualité de l'IA dans tous les cas.

## Ce que j'ai appris

- **L'IA calcule mal les prix.** C'est donc le code qui s'en charge ([incident 001](../incidents/incident-001-plats-hors-budget.md)).
- **L'IA peut tomber en panne.** Il faut une solution qui fonctionne sans elle ([incident 002](../incidents/incident-002-gemini-indisponible.md)).
- **L'utilisateur doit être prévenu.** Un message indique quand le menu vient du secours et que les prix ne sont peut-être pas à jour.

## Ma décision

**Je continue le projet, comme application de démonstration.**

L'idée fonctionne : l'IA apporte la variété, et le code garantit le budget.

Avant de l'ouvrir à de vrais utilisateurs, il faudra :

1. réduire l'attente avant le menu de secours ;
2. trouver une source de prix réels ;
3. prendre l'offre payante de Gemini, pour avoir plus de demandes et mieux protéger les données ;
4. héberger l'application en ligne avec une connexion sécurisée (HTTPS) ;
5. évaluer l'IA sur un plus grand nombre de menus.

Si je ne trouve pas de prix réels, l'application restera une aide avec des prix estimés, et ce sera clairement indiqué.