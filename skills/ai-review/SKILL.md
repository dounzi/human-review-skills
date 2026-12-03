---
name: ai-review
description: Fait relire une branche par des sous-agents en contexte neuf (spec, qualité, sécurité, tests) et corrige jusqu'à ce qu'il ne reste aucun point bloquant, avant toute review humaine. Use after implementation, before opening MRs, as step 3 of reviewable-feature, or when the user asks for an AI review of a branch.
---

# AI review

But : l'humain ne doit jamais perdre son attention sur ce qu'une IA aurait pu trouver. Son temps est réservé à la **compréhension** et au **jugement**.

## Principe : contexte neuf

Le relecteur ne doit **pas** avoir vu le développement. Lance chaque passe dans un **sous-agent séparé** qui reçoit uniquement :
- `.reviewable/<slug>/plan.md` et `decisions.md` ;
- le diff : `git diff <base>...HEAD` (et la liste des commits) ;
- l'accès en lecture au repo.

Si aucun outil de sous-agent n'est disponible, fais les passes toi-même en relisant le diff depuis zéro, une passe à la fois, et signale cette limite dans le rapport.

## Les passes

Lance-les en parallèle si possible.

1. **Conformité au plan** — tout le plan est implémenté ? rien hors périmètre ? chaque décision de `decisions.md` respectée ?
2. **Correction** — bugs, cas limites, gestion d'erreurs, concurrence, transactions, idempotence, régressions possibles sur le code existant appelant.
3. **Sécurité** — entrées non validées, autorisations, injection, secrets, données sensibles dans les logs.
4. **Tests** — les comportements du plan sont-ils testés ? les tests échoueraient-ils si le code était faux ? cas d'erreur couverts ?
5. **Lisibilité pour un humain qui devra étendre** — noms, découpage, duplication, abstractions prématurées ou manquantes, commentaires sur le *pourquoi* là où c'est non évident.
6. **Hygiène des commits** — types corrects (`mech` ne contient vraiment aucune logique ?), un commit = une intention.

Chaque relecteur rend des constats au format :

```
[BLOQUANT|IMPORTANT|MINEUR] <fichier>:<ligne> — <constat> — <scénario concret qui casse> — <correction proposée>
```

Un constat sans scénario concret est rétrogradé en MINEUR.

## Boucle de correction

1. Vérifie chaque constat toi-même : écarte les faux positifs en notant pourquoi.
2. Corrige BLOQUANT et IMPORTANT, en respectant les règles de `atomic-dev` (commits `fix(...)` ou `--fixup` puis autosquash).
3. Relance **uniquement** les passes concernées, avec un sous-agent neuf.
4. Arrête quand il ne reste aucun BLOQUANT ni IMPORTANT — ou après 3 tours : dans ce cas, liste ce qui reste et demande à l'humain.

Un désaccord de fond (ex. le relecteur conteste une décision de `decisions.md`) **ne se tranche pas entre IA** : remonte-le à l'humain.

## Rapport

Écris `.reviewable/<slug>/ai-review.md` :

```markdown
# Review IA — <feature>
## Ce qui a été vérifié
<passes effectuées, nombre de tours>
## Corrigé
<constats corrigés, 1 ligne chacun>
## Écarté (faux positifs)
<constat — raison>
## Restant (MINEUR ou à trancher par l'humain)
## Zones à risque
<ce qui mérite l'attention humaine même si rien n'a été trouvé : logique subtile, concurrence, migration, sécurité>
```

Les sections « Ce qui a été vérifié » et « Zones à risque » alimentent directement les guides de review.
