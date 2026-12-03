---
name: atomic-dev
description: Implémente un plan validé en commits atomiques typés (un commit = une intention, mécanique séparé de la logique), pour que la branche puisse ensuite être découpée proprement en MRs relisibles. Use when implementing a validated plan, as step 2 of reviewable-feature, or when the user asks for clean/atomic commits.
---

# Atomic dev

Le code doit être **découpable après coup sans chirurgie**. Cela se joue pendant le dev, pas pendant le packaging : un historique propre rend l'étape `review-packaging` quasi mécanique.

## Pré-requis

- `.reviewable/<slug>/plan.md` existe et a été validé par l'humain.
- Branche dédiée : `feat/<slug>` créée depuis la branche cible à jour.

## Règles de commit

1. **Un commit = une intention.** Si le message a besoin de « et », c'est deux commits.
2. **Mécanique et logique ne se mélangent jamais.** Un renommage, un déplacement de fichier, un reformatage, une mise à jour de lockfile, du code généré → commit séparé, *avant* le commit logique qui en a besoin.
3. **Chaque commit compile et passe les tests existants.** Lance les tests (au minimum ceux du module) avant chaque commit.
4. **Tests avec le code qu'ils testent**, dans le même commit (ou juste avant, en TDD).
5. **Ordre = ordre de lecture** : fondations d'abord (modèles, contrats), puis logique, puis branchement (routes, wiring, config).

## Format du message

```
<type>(<tranche>): <résumé à l'impératif>

<pourquoi, en 1–3 lignes — pas le quoi, le diff le montre>

Refs: D<n>   (décision(s) du decisions.md concernée(s), si applicable)
```

`<type>` est **obligatoire** et sert au tri automatique :

| type | Sens | Relu par l'humain ? |
|---|---|---|
| `mech` | Renommage, déplacement, formatage, imports, sans changement de comportement | Non — vérifié par script/CI |
| `gen` | Code ou fichiers générés (clients d'API, migrations auto, snapshots) | Non — vérifié en régénérant |
| `deps` | Ajout/MAJ de dépendance, lockfile | Seulement le manifeste |
| `feat` | Nouveau comportement | **Oui** |
| `fix` | Correction de comportement | **Oui** |
| `refactor` | Restructuration avec impact sur la conception | **Oui** |
| `test` | Tests seuls | **Oui** (lecture rapide) |
| `docs` | Documentation | **Oui** (lecture rapide) |

`<tranche>` reprend le numéro ou le nom de la tranche du plan (ex. `feat(2-retry-policy): …`).

## En cours de route

- **Écart au plan** (choix non prévu, tranche qui grossit au-delà de ~400 lignes de logique, dépendance imprévue) → arrête-toi, explique, demande. Consigne la décision dans `decisions.md`.
- **Dette ou raccourci volontaire** → note-le dans `.reviewable/<slug>/notes.md` ; il ira dans le guide de review.
- Avec des sous-agents (ex. `subagent-driven-development` de superpowers) : transmets-leur ces règles de commit telles quelles.

## Fin d'étape

Vérifie l'historique : `git log --oneline <base>..HEAD`. Chaque ligne doit avoir un type valide et une seule intention. Pour corriger un commit déjà fait, évite le rebase interactif : utilise `git commit --fixup=<sha>` puis `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash <base>`.

Lance enfin `python3 <chemin-du-skill-review-packaging>/scripts/classify_diff.py <base>` : il signale les commits sans type et les commits `mech` suspects de contenir de la logique.
