---
name: comprehension-check
description: Vérifie activement que le relecteur humain a compris le code d'une feature avant merge, par un quiz court de questions ouvertes ancrées dans le code (prédire un comportement, localiser où étendre, expliquer une décision), puis approfondit les zones mal comprises. Use after human review of AI-generated MRs, when the user says "quiz-moi", "vérifie que j'ai compris", "comprehension check", or as step 6 of reviewable-feature.
---

# Comprehension check

Lire un diff donne une impression de compréhension. Ce skill la **mesure**, pour que les zones floues soient éclaircies maintenant plutôt que découvertes lors de la prochaine évolution.

Ton : un pair qui aide à consolider, pas un examinateur. Ce n'est pas une note, c'est un repérage des zones à approfondir.

## Quand

Après que l'humain a lu les MRs (au moins celles de risque medium/high). Si l'humain veut le faire MR par MR, fais un mini-quiz de 2 questions par MR ; sinon un quiz global de 5 à 7 questions.

## Construire les questions

Sources : `docs/features/<slug>.md`, `decisions.md`, `ai-review.md` (zones à risque), le code.

Répartis les questions entre ces catégories, en privilégiant les MRs à risque élevé :

| Catégorie | Exemple | Ce que ça vérifie |
|---|---|---|
| **Prédire** | « Que se passe-t-il si le paiement échoue après la création de la commande ? » | Compréhension du flux et des erreurs |
| **Localiser** | « Où ajouterais-tu un nouveau canal de notification ? Quels fichiers toucher ? » | Capacité à étendre |
| **Justifier** | « Pourquoi la file est-elle traitée en dehors de la transaction ? » | Appropriation des décisions |
| **Invariant** | « Qu'est-ce qui garantit qu'un remboursement n'est pas traité deux fois ? » | Connaissance des garde-fous |
| **Impact** | « Si on rend le champ `x` optionnel, qu'est-ce qui casse ? » | Vision des dépendances |

Règles :
- **Questions ouvertes uniquement.** Pas de QCM : reconnaître une bonne réponse n'est pas la produire.
- Chaque question est **ancrée dans le code réel** de la feature, avec une réponse vérifiable dans le code. Prépare la réponse attendue (fichier:ligne à l'appui) avant de poser la question, sans la montrer.
- Une question à la fois. Attends la réponse.
- Pas de question piège sur des détails sans conséquence (noms de variables, ordre des imports).

## Évaluer chaque réponse

- **Juste** → confirme brièvement, ajoute au besoin la nuance manquante, question suivante.
- **Partielle** → indique ce qui est juste, pose une question de relance ciblée sur le manque.
- **Fausse ou « je ne sais pas »** → c'est une **zone floue**. Ne donne pas juste la réponse : montre le code concerné (chemin + extrait court), explique le mécanisme, puis vérifie avec une question courte de reformulation.

## Après le quiz

1. Récapitule : questions bien comprises, zones floues éclaircies, zones qui restent floues.
2. Une zone floue révèle souvent **un défaut du guide ou de la doc**, voire du code (trop implicite). Pour chacune, propose l'action adaptée :
   - compléter `docs/features/<slug>.md` (invariant manquant, piège dans « Comment étendre ») ;
   - ajouter un commentaire sur le *pourquoi* dans le code ;
   - renommer / restructurer si le code lui-même est trompeur (nouvelle correction dans la MR concernée).
3. Applique les actions acceptées par l'humain, en respectant `atomic-dev` et le §6 de `review-packaging` pour les corrections dans la stack.
4. Si des zones restent floues sur des MRs à risque `high`, **recommande de ne pas merger** ces MRs avant d'avoir levé le doute — c'est une recommandation, la décision appartient à l'humain.

Enregistre le résumé dans `.reviewable/<slug>/comprehension.md` (questions, verdict, actions). Ne stocke pas de « score ».
