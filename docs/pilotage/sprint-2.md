# Sprint 2 : du 23 novembre 2026 au 2 janvier 2027

**Projet :** Éco-Frigo, planificateur de repas selon un budget.
**Méthode :** Scrum allégé, suivi dans GitHub Projects.
**Rôles :** je suis à la fois Product Owner, développeur et Scrum Master.

## 1. Objectif

Donner toujours un menu à l'utilisateur, même quand Gemini est en panne.

Cet objectif s'est imposé pendant le sprint, quand les pannes de Gemini se sont répétées en décembre.

## 2. Ce qui a changé par rapport au cadre prévu

| Prévu | Réalisé | Raison |
|---|---|---|
| Un sprint de 2 semaines | Une période de 6 semaines | Peu d'activité entre le 26 novembre et le 30 décembre |
| Un point quotidien à chaque séance | Pas de point écrit | Je travaille seul et je n'ai pas gardé cette habitude |

J'ai reconstitué les dates ci-dessous avec l'historique Git et les mesures MLflow.

## 3. Ce qui a été fait

| Date | Travail | Compétence |
|---|---|---|
| 25 novembre | Corrections de Docker, benchmark des services d'IA et documentation de Gemini (PR #67, #68 et #59) | C7, C8, C19 |
| 20 et 27 décembre | Essais de l'application : 9 générations sur 10 échouent. L'alerte après 3 échecs se déclenche le 27 | C11 |
| 31 décembre | Menu de secours composé sans Gemini, avec un avertissement sur les prix | C10, C17 |
| 31 décembre | Boutons « Modifier mes critères » et « Générer un nouveau menu » | C10, C17 |
| 31 décembre | 4 nouveaux tests : 58 tests au total | C12, C18 |
| 2 janvier | Essai avec Docker et rédaction des documents : README, CI/CD, preuve de concept, incident 002 | C13, C15, C19, C21 |

## 4. Imprévus et décisions

| Imprévu | Décision |
|---|---|
| Gemini est souvent surchargé ou trop lent | Le code compose un menu de secours avec les produits de la base |
| « Générer un nouveau menu » aurait réaffiché le menu du cache | Ce bouton ne lit pas le cache |
| Pendant l'essai du 2 janvier, le secours arrive après 61 secondes | Réduire le nombre d'essais au prochain sprint |

## 5. Revue de sprint (2 janvier)

**Résultat :** l'objectif est atteint. Pendant une vraie panne de Gemini, l'utilisateur a reçu un menu de 7 jours avec l'avertissement.

**Démonstration :**

1. Générer un menu, puis modifier les critères.
2. Demander un nouveau menu.
3. Montrer le menu de secours et son message.
4. Montrer l'échec de Gemini dans MLflow.

**Non terminé :** la carte #27 (niveau de réflexion réduit de Gemini) est dans une branche, mais n'est pas fusionnée.

## 6. Rétrospective

**Ce qui a bien marché**

- L'alerte et MLflow ont montré le problème avec des chiffres.
- Les tests ont permis de modifier le code sans casser le reste.
- L'application fonctionne maintenant sans dépendre totalement de Gemini.

**Ce qui a moins bien marché**

- Le sprint a duré trop longtemps.
- Je n'ai pas écrit de points quotidiens.
- La documentation avait pris du retard sur le code.

**Actions pour le prochain sprint**

1. Revenir à des sprints de 2 semaines.
2. Écrire 3 lignes à la fin de chaque séance.
3. Mettre à jour la documentation dans la même pull request que le code.

## 7. Prochain sprint

| Priorité | Travail |
|---|---|
| Haute | Réduire l'attente avant le menu de secours |
| Haute | Refuser un budget inférieur à 1 € ou un foyer sans adulte dans l'API |
| Haute | Corriger la balise `<main>` de l'interface |
| Moyenne | Décider si la carte #27 est gardée ou abandonnée |
| Moyenne | Tester l'interface avec Lighthouse et un lecteur d'écran |
| Basse | Adapter une recette et créer la liste de courses |