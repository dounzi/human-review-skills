---
name: review-packaging
description: Transforme une branche trop grosse en stack de MRs relisibles — isole le mécanique (renommages, formatage, généré, lockfiles) dans une MR vérifiée par script, découpe la logique en tranches ≤ ~400 lignes qui compilent seules, ouvre les MRs chaînées (glab ou gh) et prouve que la stack reproduit exactement la branche d'origine. Use when a branch/MR/PR is too big to review, to split a PR/MR, create stacked MRs or stacked diffs, or as step 4 of reviewable-feature.
---

# Review packaging

Une MR de 100 fichiers contient souvent une majorité de changements **mécaniques** qu'un humain n'a pas besoin de lire ligne à ligne, et une minorité de **logique** qui mérite toute son attention. Ce skill sépare les deux puis découpe la logique en tranches digestes.

Scripts fournis (dans le dossier de ce skill) :
- `scripts/classify_diff.py <base> [head]` — classe commits et fichiers, compte les lignes de logique, signale les anomalies.
- `scripts/verify_stack.sh <origine> <b1> <b2> …` — prouve que la stack est identique à l'origine et bien chaînée ; avec `TEST_CMD=…`, lance les tests sur chaque tranche.

## 1. Analyser

```bash
python3 scripts/classify_diff.py origin/<cible> feat/<slug>
```

Lis les alertes :
- **Commit sans type** ou **commit `mech` suspect** → si la branche vient de `atomic-dev`, corrige l'historique d'abord. Si c'est une branche existante non préparée, passe au §2bis.
- **Commit dépassant le budget à lui seul** → il faudra le scinder (§2bis) ou justifier sa taille dans le guide.

## 2. Proposer le découpage

Construis `.reviewable/<slug>/stack.md` :

```markdown
# Stack — <feature>
Base : <branche cible>

| # | Branche | Contenu | Commits | Logique | Tests | Risque |
|---|---|---|---|---:|---:|---|
| 0 | stack/<slug>/00-mecanique | Renommages, formatage, généré, deps | abc, def | 0 | 0 | low |
| 1 | stack/<slug>/01-<nom> | <capacité apportée> | … | 220 | 140 | medium |
| … |
```

Règles :
1. **MR 0 = mécanique** (`mech`, `gen`, `deps`), si elle peut s'appliquer avant la logique. Sinon, laisse chaque commit mécanique juste avant la tranche qui en dépend, et signale-le dans le guide.
2. **Une tranche = une intention compréhensible seule**, de préférence une des tranches du `plan.md`.
3. **≤ ~400 lignes de logique** par tranche (tests non comptés). Au-delà, scinde ou justifie.
4. **Ordre = dépendances** : fondations (modèles, contrats) → logique → branchement (routes, config, flags).
5. Une tranche qui active un comportement visible avant que la suite soit prête doit être derrière un **feature flag** ou non branchée.
6. **Risque** : `high` si migration de données, sécurité/autorisation, argent, concurrence, suppression ; `low` si purement additif et isolé ; sinon `medium`.

**Présente le tableau à l'humain et attends sa validation avant de créer quoi que ce soit sur la forge.**

## 2bis. Branche non préparée (historique mélangé)

Si les commits ne sont pas atomiques :
1. Pars d'une branche de travail : `git checkout -b split/<slug> origin/<cible>`.
2. Pour chaque tranche, applique uniquement les hunks concernés depuis la branche d'origine : `git checkout feat/<slug> -- <fichiers>` pour les fichiers entièrement dans la tranche, `git diff origin/<cible> feat/<slug> -- <fichier> > /tmp/f.patch`, puis édite le patch et `git apply --cached /tmp/f.patch` pour les fichiers partagés.
3. Commite chaque tranche avec un message typé (`atomic-dev`), vérifie qu'elle compile.
4. Continue au §3 avec ces commits.

Ne fais jamais de split « par type de fichier » (tous les modèles, puis tous les services) : c'est plus petit mais pas plus relisible.

## 3. Construire les branches

Pour chaque tranche, dans l'ordre :

```bash
git checkout -b stack/<slug>/01-<nom> <branche précédente ou origin/<cible>>
git cherry-pick <commits de la tranche>
```

Puis :

```bash
TEST_CMD="<commande de test du projet>" scripts/verify_stack.sh feat/<slug> stack/<slug>/00-mecanique stack/<slug>/01-… …
```

**Si le haut de la stack diffère de `feat/<slug>`, ne pousse rien** : trouve le hunk perdu ou ajouté et corrige.

## 4. Vérifier le mécanique automatiquement

Pour la MR 0, produis une preuve plutôt qu'un diff à lire :
- **Formatage** : relance le formateur du projet sur la base et compare ; ou `git diff -w --ignore-blank-lines` vide.
- **Renommages** : `git diff -M100% --name-status` ne montre que des `R100` (ou liste les fichiers non-R100 et pourquoi).
- **Généré** : régénère depuis la source et montre que le diff est vide.
- **Deps** : liste les paquets ajoutés/mis à jour avec leur version ; le lockfile n'est pas à relire.

Ces preuves vont dans la description de la MR 0.

## 5. Ouvrir les MRs

Les descriptions sont rédigées par `comprehension-guide`. Si ce skill n'est pas utilisé, mets au minimum l'intention, la position dans la stack et le risque.

**GitLab** — GitLab regroupe automatiquement en stack les MRs dont la cible est la branche source d'une autre MR ouverte :

```bash
git push -u origin stack/<slug>/00-mecanique stack/<slug>/01-…   # toutes les branches
glab mr create --source-branch stack/<slug>/00-mecanique --target-branch <cible> \
  --title "[<slug> 0/N] Mécanique : …" --description "$(cat .reviewable/<slug>/mr-00.md)" --label "risk::low"
glab mr create --source-branch stack/<slug>/01-<nom> --target-branch stack/<slug>/00-mecanique \
  --title "[<slug> 1/N] …" --description "$(cat .reviewable/<slug>/mr-01.md)" --label "risk::medium"
# …
```

Alternative : `glab stack` (expérimental) si l'équipe l'utilise déjà — `glab stack create <slug>`, puis `glab stack save` par tranche, puis `glab stack sync`.

**GitHub** :

```bash
gh pr create --head stack/<slug>/01-<nom> --base stack/<slug>/00-mecanique --title "[<slug> 1/N] …" --body-file …
```

ou l'extension `gh stack` si installée.

Si un label `risk::*` n'existe pas dans le projet, ne le crée pas sans demander : mets le risque dans le titre (`[risk:high]`).

## 6. Après review

Une correction demandée sur la MR k se fait **sur la branche k**, puis on rebase les branches au-dessus :

```bash
git checkout stack/<slug>/0k-… && <corriger> && git commit
for b in <branches au-dessus, dans l'ordre>; do git rebase --onto <branche dessous mise à jour> <ancien sha de la branche dessous> "$b"; done
git push --force-with-lease origin <branches modifiées>
```

Relance `verify_stack.sh` (en comparant cette fois au haut de la stack précédent + la correction). Avec `glab stack`, `glab stack amend` + `glab stack sync` font le rebase.
