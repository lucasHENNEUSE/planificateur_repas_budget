# Incident 002 : aucun menu quand Gemini est indisponible

- **Date :** du 20 au 31 décembre 2026
- **Problématique :** forte. L'utilisateur attend jusqu'à une minute et ne reçoit aucun menu.

## 1. Résumé

Quand Gemini était surchargé ou trop lent, la page affichait « La génération des menus a échoué ». L'application dépendait entièrement de Gemini pour composer un nouveau menu. Désormais, si Gemini échoue, le code compose un menu de secours avec les produits déjà enregistrés dans MongoDB et prévient l'utilisateur.

## 2. Comment l'incident a été repéré

L'alerte prévue après 3 échecs de suite s'est déclenchée le 27 décembre dans `logs/api_eco_frigo.log` :

```
2026-12-27 14:20:38 - WARNING - ALERTE IA | 3 échecs de génération de suite
2026-12-27 14:25:06 - WARNING - ALERTE IA | 7 échecs de génération de suite
```

MLflow montre l'étendue du problème : du 20 au 31 décembre, 10 générations sur 12 ont échoué.

| Date | Échecs | Réussites | Durée des échecs |
|---|---|---|---|
| 20 décembre | 2 | 1 | 60 s |
| 27 décembre | 7 | 0 | de 24 à 60 s |
| 31 décembre | 1 | 1 | 57 s |

## 3. Reproduction en environnement de développement

La panne de Gemini ne se commande pas. Je la simule avec une clé invalide :

1. Dans `.env`, remplacer la valeur de `GOOGLE_API_KEY` par `fausse_cle`.
2. Lancer l'application (`python3 main.py`) et se connecter.
3. Choisir un magasin et un budget jamais demandés, sinon le menu vient du cache.
4. Lancer la génération.

Résultat avec l'ancienne version : message d'échec et aucun menu.

## 4. Analyse des causes

- **Surcharge de Gemini :** 3 échecs portent le message « Gemini est surchargé » (erreur 503), malgré les nouvelles tentatives.
- **Réponse trop lente :** 5 échecs durent environ 60 secondes, soit le délai maximum réglé dans le code. Cela indique un dépassement du délai. Le journal ne garde qu'un message général (« Gemini a renvoyé une erreur »), donc je ne peux pas le confirmer pour chaque cas.
- **Cause dans mon application :** aucune solution de remplacement n'était prévue. Un échec de Gemini devenait un échec pour l'utilisateur.

## 5. Solution, étape par étape

1. **Attendre moins longtemps** (`IA/llm_service.py`) : le délai maximum d'un appel passe de 60 à 30 secondes.
2. **Composer un menu sans IA** (`IA/rag_service.py`) : la fonction `generer_menu_secours` associe un plat principal et un accompagnement pris dans la base, en respectant le budget.
3. **Déclencher le secours** (`api/api_routes.py`) : si Gemini échoue, la route utilise cette fonction et renvoie `"secours": true`.
4. **Prévenir l'utilisateur** (`templates/index.html`) : un message indique que Gemini est indisponible et que les prix ne sont peut-être pas à jour. Il a le rôle `alert` pour être annoncé par les lecteurs d'écran.
5. **Garder la trace de la panne :** MLflow enregistre toujours l'échec de Gemini, même si l'utilisateur reçoit un menu. L'alerte après 3 échecs continue donc de fonctionner.

## 6. Vérification

- **Test automatique** `test_menu_de_secours_sans_gemini` : 7 jours, 2 plats par jour, sans appel à Gemini.
- **Test automatique** `test_generation_secours` : Gemini échoue, l'utilisateur reçoit le menu et MLflow note l'échec.
- **Test automatique** `test_generation_echec` : si le secours échoue aussi, un message d'erreur est renvoyé.
- **Commande :** `python -m pytest` donne 56 tests réussis.
- **Test manuel (2 janvier 2027, avec Docker) :** Gemini a renvoyé deux erreurs 503, puis une erreur 504 (délai dépassé). L'application a affiché un menu de secours de 7 jours avec le message d'avertissement. L'échec a été enregistré dans MLflow, avec une durée de 61 secondes.

## 7. Limites connues

- Les noms des plats de secours sont simples : « Filet de poulet et Riz ».
- Une recette absente du cache a toujours besoin de Gemini.
- Aucun menu n'est possible si aucun produit du magasin ne respecte le budget.
- Les prix sont simulés par le code dans tous les cas, car Open Food Facts n'en fournit pas.
- Le 2 janvier, l'attente a duré 61 secondes à cause de 3 essais de suite. Les menus n'ont plus qu'un seul essai, avec un délai de 30 secondes.
- Avec un délai plus court, une réponse lente mais correcte est perdue : une réussite du 20 décembre avait pris 59 secondes.

## 8. Ce que j'en retiens

- Un service d'IA externe peut tomber en panne : il faut prévoir une solution qui n'en dépend pas.
- Un résultat plus simple, annoncé clairement, vaut mieux qu'une page d'erreur.
- Le suivi doit montrer la panne même quand l'utilisateur ne la voit plus.