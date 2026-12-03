---
name: design-with-human
description: Co-construit avec l'humain la spec et l'architecture d'une feature AVANT tout code, pour que l'humain possède le modèle mental du système. Use before implementing any non-trivial feature, when the user says "conçoit", "design", "spec", "plan", or as step 1 of reviewable-feature.
---

# Design with human

Le modèle mental d'un système se forme quand on **prend les décisions**, pas quand on lit le résultat. Cette étape fait prendre à l'humain toutes les décisions structurantes, rapidement, avant que l'IA n'écrive du code.

**Interdit dans cette étape : écrire du code de production.** Des extraits de signatures ou de schémas sont autorisés pour illustrer une option.

## 1. Explorer avant de demander

Lis le code existant concerné : modules touchés, conventions, patterns déjà utilisés pour des problèmes similaires, tests existants. Ne pose pas à l'humain une question à laquelle le code répond.

## 2. Clarifier le besoin

Pose les questions **une par une**, en proposant à chaque fois ta meilleure hypothèse (« Je pars sur X parce que Y, ça te va ? »). Couvre :
- le comportement attendu et les cas limites ;
- ce qui est explicitement **hors périmètre** ;
- les comportements en cas d'erreur ;
- les contraintes (perf, sécurité, compatibilité, migration de données).

## 3. Présenter les décisions d'architecture

Pour chaque décision structurante, présente **2 ou 3 options** avec leurs compromis, et ta recommandation. Exemples de décisions structurantes :
- où vit la logique (quel module, quelle couche) ;
- modèle de données et migrations ;
- contrats d'API (entrées, sorties, erreurs) ;
- nouvelles dépendances ;
- synchrone vs asynchrone, transactions, idempotence ;
- points d'extension prévus.

L'humain tranche. Note chaque décision dans `.reviewable/<slug>/decisions.md` :

```markdown
## D1 — <titre court>
- Contexte : …
- Options : A) … B) … C) …
- Choix : B
- Raison : …
- Conséquence pour l'extension future : …
```

## 4. Rédiger le plan

Écris `.reviewable/<slug>/plan.md` :

```markdown
# <Feature>

## Objectif
## Hors périmètre
## Vue d'ensemble
<schéma texte : points d'entrée → modules → stockage ; flux de données principal>
## Décisions
<renvoi vers decisions.md, une ligne par décision>
## Découpage prévu en tranches
<!-- 1 tranche ≈ 1 future MR, ≤ ~400 lignes de logique, ordonnées de la fondation vers les usages -->
1. <tranche> — <ce qu'elle apporte> — <fichiers principaux> — <tests>
2. …
## Points d'extension prévus
<où et comment on ajoutera des choses plus tard>
## Risques
```

Le découpage en tranches **dès la conception** est ce qui rend l'étape 4 propre. Préfère des tranches **verticales** (une capacité complète, testable) aux tranches horizontales (tous les modèles, puis tous les services…), sauf pour une fondation partagée.

## 5. Faire valider

Présente le plan de manière lisible (vue d'ensemble + liste des décisions + tranches). Demande une validation explicite. Itère jusqu'à obtenir un « ok » clair. **Ne passe pas à `atomic-dev` sans cette validation.**
