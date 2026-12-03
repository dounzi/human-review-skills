#!/usr/bin/env bash
# Vérifie qu'une stack de branches reproduit exactement la branche d'origine
# et que chaque branche intermédiaire est saine.
#
# Usage : verify_stack.sh <branche-origine> <branche-1> [<branche-2> ...]
#   (branches de la stack dans l'ordre, de la plus basse à la plus haute)
#
# Option : TEST_CMD="make test" verify_stack.sh ...  pour lancer les tests sur chaque tranche.
set -euo pipefail

if [ "$#" -lt 2 ]; then
  sed -n '2,9p' "$0"
  exit 2
fi

origin="$1"; shift
stack=("$@")
top="${stack[${#stack[@]}-1]}"
status=0

echo "== Égalité de contenu : $origin vs $top"
if git diff --quiet "$origin" "$top"; then
  echo "OK — le haut de la stack est identique à $origin"
else
  echo "ÉCHEC — différences entre $origin et $top :"
  git diff --stat "$origin" "$top"
  status=1
fi

echo
echo "== Chaînage des branches"
prev=""
chain_ok=1
for b in "${stack[@]}"; do
  if [ -n "$prev" ] && ! git merge-base --is-ancestor "$prev" "$b"; then
    echo "ÉCHEC — $prev n'est pas un ancêtre de $b"
    chain_ok=0
    status=1
  fi
  prev="$b"
done
[ "$chain_ok" -eq 1 ] && echo "OK — chaque branche s'appuie sur la précédente"

if [ -n "${TEST_CMD:-}" ]; then
  echo
  echo "== Tests sur chaque tranche ($TEST_CMD)"
  current="$(git rev-parse --abbrev-ref HEAD)"
  if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "ABANDON — arbre de travail non propre, impossible de changer de branche"
    exit 1
  fi
  for b in "${stack[@]}"; do
    git checkout -q "$b"
    if bash -c "$TEST_CMD" >/tmp/verify_stack_"${b//\//_}".log 2>&1; then
      echo "OK     $b"
    else
      echo "ÉCHEC  $b (log : /tmp/verify_stack_${b//\//_}.log)"
      status=1
    fi
  done
  git checkout -q "$current"
fi

exit "$status"
