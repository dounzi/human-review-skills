---
name: comprehension-guide
description: Rédige, pour chaque MR d'une stack, un guide de lecture qui construit le modèle mental du relecteur (intention, ordre de lecture, décisions, zones à risque, ce que l'IA a déjà vérifié), et produit une doc durable docs/features/<slug>.md avec une section « Comment étendre ». Use when writing MR/PR descriptions for AI-generated code, documenting a feature for future maintainers, or as step 5 of reviewable-feature.
---

# Comprehension guide

Deux livrables, deux durées de vie :
- **Le guide de lecture** (description de chaque MR) aide à *relire* une tranche. Il disparaît avec la MR.
- **La doc de feature** (`docs/features/<slug>.md`, commitée) aide à *étendre* la feature dans six mois. Elle reste.

Sources : `plan.md`, `decisions.md`, `notes.md`, `ai-review.md`, `stack.md`, et le code.

Règle d'écriture commune : **explique le pourquoi et le comment ça s'articule ; le quoi est dans le diff.** Pas de paraphrase du code ligne à ligne. Pas de superlatifs. Cite des chemins de fichiers et des noms de fonctions précis.

## A. Guide de lecture d'une MR

Fichier `.reviewable/<slug>/mr-<NN>.md`, utilisé comme description de la MR :

```markdown
## [<slug> NN/N] <titre>

**Risque : low | medium | high** — <une phrase : pourquoi>
**Stack :** ← MR précédente : <titre> · → MR suivante : <titre>
**Doc de la feature :** docs/features/<slug>.md

### Intention
<2–4 phrases : ce que cette tranche apporte au système, et pourquoi maintenant dans la stack>

### Où ça s'insère
<schéma texte minimal : appelant → nouveau code → appelé / stockage. Montre aussi ce qui N'EST PAS encore branché si c'est le cas.>

### Ordre de lecture conseillé
1. `chemin/fichier.ext` — <ce qu'on y trouve, ce qu'il faut regarder>
2. …
<ordre logique d'exécution ou de dépendance, jamais alphabétique. Les tests en dernier, présentés comme la spec exécutable.>

### Décisions prises
- **D2 — <titre>** : <choix> plutôt que <alternative>, parce que <raison>.

### À regarder attentivement
<les 1–3 endroits où un humain doit concentrer son jugement : logique subtile, invariants, cas d'erreur, concurrence. Pour chacun : fichier:ligne et la question à se poser.>

### Déjà vérifié par l'IA
<extrait de ai-review.md pour cette tranche : ce qui a été contrôlé, ce qui a été corrigé. Permet au relecteur de ne pas refaire ce travail.>

### Limites connues / dette volontaire
<depuis notes.md ; « aucune » si aucune>
```

Pour la **MR 0 (mécanique)**, remplace « Ordre de lecture » et « Décisions » par les **preuves** produites par `review-packaging` (§4) et une liste des catégories de changements. Le message clé : « cette MR se valide sur preuves, pas en lecture ligne à ligne ».

Longueur cible : lisible en 3 minutes. Si le guide dépasse ~80 lignes, la tranche est probablement trop grosse.

## B. Doc durable de la feature

Fichier `docs/features/<slug>.md` (adapte le dossier si le projet a déjà une convention : `docs/adr/`, `doc/`, wiki…). Commite-la dans **la dernière MR** de la stack, ou dans la première si l'équipe préfère relire la doc avant le code — demande si tu ne sais pas.

```markdown
# <Feature>

> Statut : en production depuis <date/version> · Responsable : <équipe/personne si connue>

## En une phrase
## Vue d'ensemble
<schéma texte des composants et du flux de données principal ; points d'entrée (routes, jobs, événements) ; où sont stockées les données>

## Composants
| Module / fichier | Responsabilité | Dépend de |
|---|---|---|

## Décisions de conception
<chaque décision de decisions.md : choix, alternatives écartées, raison. C'est la partie qui évite qu'on « corrige » plus tard un choix délibéré.>

## Invariants et hypothèses
<ce qui doit rester vrai pour que le code fonctionne : ordre des opérations, unicité, idempotence, formats, limites. Pour chacun : où il est garanti (code, contrainte DB, test).>

## Comment étendre
<La section la plus importante. Pour chaque évolution probable :>
### Ajouter <un nouveau X>
1. <fichier à modifier et quoi y faire>
2. <enregistrement / config / migration éventuelle>
3. <test à écrire, en s'inspirant de `chemin/du/test`>
⚠️ Piège : <ce qui casse si on oublie quelque chose>

### Modifier <comportement Y>
…

## Ce que la feature ne fait pas (volontairement)
## Tests
<où ils sont, ce qu'ils couvrent, comment les lancer>
## Historique
- <date> — création (MRs !<n>…!<m>)
```

Pour trouver les évolutions probables de « Comment étendre » : reprends les points d'extension du `plan.md`, les éléments « hors périmètre » qui pourraient arriver plus tard, et toute liste/enum/stratégie que le code rend extensible.

## Vérification

Avant de publier, relis chaque guide en te posant la question : *un développeur compétent qui n'a jamais vu cette feature peut-il, avec ce guide et le diff, expliquer ce que fait la tranche et pourquoi ?* Vérifie que chaque chemin et nom de fonction cité existe réellement dans la branche.
