---
name: reviewable-feature
description: Orchestre le développement complet d'une feature par l'IA de façon à ce qu'un humain puisse la relire ET la comprendre assez pour l'étendre ensuite. Use when the user asks to develop/implement a feature end-to-end with human review, mentions MRs or PRs too large to review, "reviewable feature", "feature relisible", or wants AI-built code a human can maintain.
---

# Reviewable Feature — orchestrateur

Objectif : livrer une feature développée par l'IA sous forme d'une **stack de MRs relisibles**, accompagnée de ce qu'il faut pour que l'humain **comprenne en détail** le code et puisse **construire par-dessus**.

Ce n'est pas un pipeline de vitesse. Chaque étape protège la compréhension humaine. Ne saute aucune étape sans l'accord explicite de l'humain.

## Étapes

| # | Skill | Sortie | Point d'arrêt humain |
|---|---|---|---|
| 1 | `design-with-human` | `.reviewable/<slug>/plan.md` validé | **Oui — obligatoire** |
| 2 | `atomic-dev` | Branche avec commits atomiques typés | Non (sauf blocage ou écart au plan) |
| 3 | `ai-review` | `.reviewable/<slug>/ai-review.md`, tous les points bloquants corrigés | Non (sauf désaccord non tranché) |
| 4 | `review-packaging` | Stack de MRs + `.reviewable/<slug>/stack.md` | **Oui — valider le découpage avant push** |
| 5 | `comprehension-guide` | Description de chaque MR + `docs/features/<slug>.md` | Non |
| 6 | `comprehension-check` | Quiz passé, zones floues approfondies | **Oui — c'est l'humain qui répond** |

## Démarrage

1. Choisis un `<slug>` court en kebab-case pour la feature (ex. `retry-paiements`).
2. Crée `.reviewable/<slug>/` et vérifie que `.reviewable/` est dans le `.gitignore` du projet ; sinon, propose de l'ajouter.
3. Détecte la forge : `git remote get-url origin`. GitLab → `glab`, GitHub → `gh`. Vérifie que la CLI est authentifiée (`glab auth status` / `gh auth status`). Si elle ne l'est pas, signale-le dès maintenant : l'étape 4 en dépend.
4. Crée une liste de tâches avec les 6 étapes et tiens-la à jour.

## Règles transverses

- **L'humain décide les choix structurants.** Si pendant le dev tu dois faire un choix non couvert par le plan (nouvelle table, nouvelle dépendance, changement de contrat d'API, comportement en cas d'erreur), arrête-toi et demande. Note la décision dans le plan.
- **Trace chaque décision** dans `.reviewable/<slug>/decisions.md` au fil de l'eau : contexte, options envisagées, choix, raison. Ce fichier alimente l'étape 5.
- **Aucun code non relu par l'IA n'atteint l'humain** : l'étape 3 précède toujours l'étape 4.
- **Aucune MR ne dépasse ~400 lignes de logique** (hors tests, hors mécanique). Si c'est impossible, explique pourquoi dans le guide de la MR.

## Reprise

Si `.reviewable/<slug>/` existe déjà, lis `plan.md`, `decisions.md` et l'état de la liste de tâches, puis reprends à la première étape non terminée. Annonce en une phrase où tu reprends.

## Fin

Résume pour l'humain : nombre de MRs et leur ordre, lien vers `docs/features/<slug>.md`, zones identifiées comme à risque, résultat du quiz. Ne recopie pas les guides : ils sont dans les MRs.
