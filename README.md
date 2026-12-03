# human-review-skills

Skills pour agents de code (Claude Code, Codex, Cursor…) qui permettent de **laisser l'IA développer une feature entière** tout en garantissant que **l'humain comprend en détail ce qui a été codé** — assez pour faire évoluer la feature lui-même ensuite.

## Le problème

Les agents produisent des MRs de 100 fichiers. Personne ne les relit vraiment : on survole, on approuve, et le code entre dans la base sans que personne n'en ait de modèle mental. C'est la *comprehension debt* : le code marche, mais plus personne ne sait pourquoi, ni comment l'étendre sans casser quelque chose.

Repères :
- La review perd en efficacité au-delà de **200–400 lignes** à la fois (étude SmartBear / Cisco, 2 500 reviews).
- Le guide Google recommande ~100 lignes par changement et considère 1 000 lignes comme trop.
- Le modèle mental se construit en **prenant les décisions**, pas en lisant un diff après coup.

## Le pipeline

```
 1. design-with-human     L'humain co-valide spec + architecture         ← le modèle mental naît ici
 2. atomic-dev            L'IA développe, en commits atomiques typés
 3. ai-review             Review IA par sous-agents en contexte neuf
 4. review-packaging      Tri mécanique / logique + stack de MRs (glab stack / gh stack)
 5. comprehension-guide   Guide de lecture par MR + doc durable « Comment étendre »
 6. comprehension-check   Quiz de compréhension avant merge
```

`reviewable-feature` orchestre l'ensemble. Chaque skill peut aussi être utilisé seul (ex. `review-packaging` sur une branche existante trop grosse).

## Principes

1. **L'humain décide, l'IA exécute.** Les choix structurants passent par l'humain avant la moindre ligne de code.
2. **Le mécanique ne se relit pas, il se vérifie.** Renommages, formatage, fichiers générés, lockfiles : isolés et vérifiés par script/CI.
3. **Une MR = une intention, ≤ ~400 lignes de logique**, compile et passe ses tests seule.
4. **La compréhension doit survivre à la MR.** Ce qui est utile pour étendre la feature va dans le repo (`docs/features/`), pas dans une description de MR qui disparaît.
5. **On vérifie la compréhension, on ne la suppose pas.** Le quiz final révèle les zones floues avant qu'elles ne coûtent cher.

## Installation

### Claude Code (plugin)

```
/plugin marketplace add dounzi/human-review-skills
/plugin install human-review-skills@human-review-skills
```

### Skills seuls (Claude Code, Codex, Cursor… via skills.sh)

```
npx skills add https://github.com/dounzi/human-review-skills
```

### Manuel

```bash
git clone https://github.com/dounzi/human-review-skills ~/human-review-skills
cp -r ~/human-review-skills/skills/* ~/.claude/skills/
```

## Prérequis

- `git` ≥ 2.38
- `glab` (GitLab, recommandé) avec `glab stack` — ou `gh` + l'extension `gh-stack` (GitHub)
- Python ≥ 3.9 pour les scripts de `review-packaging`

## Artefacts produits

| Fichier | Durée de vie | Rôle |
|---|---|---|
| `docs/features/<feature>.md` | **permanent** (commité) | Vue d'ensemble, décisions, invariants, « Comment étendre » |
| `.reviewable/<feature>/plan.md` | le temps de la feature | Plan validé par l'humain |
| `.reviewable/<feature>/ai-review.md` | le temps de la feature | Rapport de review IA |
| `.reviewable/<feature>/stack.md` | le temps de la feature | Découpage en MRs |
| Description de chaque MR | jusqu'au merge | Guide de lecture de la tranche |

Ajouter `.reviewable/` au `.gitignore` du projet cible.

## Compatibilité

Conçu pour fonctionner seul ou par-dessus [obra/superpowers](https://github.com/obra/superpowers) : `design-with-human` et `atomic-dev` peuvent être remplacés par `brainstorming` / `writing-plans` / `subagent-driven-development`, à condition de respecter le format de commits décrit dans `atomic-dev`.

## Licence

MIT
