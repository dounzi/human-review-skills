#!/usr/bin/env python3
"""Classe les commits et fichiers d'une branche en « mécanique » vs « logique ».

Usage :
    classify_diff.py <base> [<head>] [--json]

Sortie : un rapport markdown (ou JSON) avec, par commit :
  - le type déclaré (préfixe conventionnel : mech, gen, deps, feat, fix, ...)
  - les lignes de logique (hors tests, lockfiles, fichiers générés)
  - des alertes : commit sans type, commit `mech` qui semble contenir de la logique
et un total de lignes de logique pour estimer le nombre de MRs.

Aucune dépendance hors bibliothèque standard.
"""
from __future__ import annotations

import fnmatch
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field

MECHANICAL_TYPES = {"mech", "gen", "deps"}
KNOWN_TYPES = MECHANICAL_TYPES | {"feat", "fix", "refactor", "test", "docs", "chore", "perf", "build", "ci", "style"}
LOGIC_BUDGET_PER_MR = 400

LOCKFILES = [
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock",
    "uv.lock", "Cargo.lock", "go.sum", "composer.lock", "Gemfile.lock", "gradle.lockfile",
    "*.lock",
]
GENERATED = [
    "*generated*", "*.gen.*", "*_pb2.py", "*.pb.go", "*.min.js", "*.snap",
    "**/__snapshots__/**", "**/migrations/*_auto_*", "dist/**", "build/**",
]
TESTS = [
    "test/**", "tests/**", "**/test/**", "**/tests/**", "spec/**", "**/spec/**",
    "*_test.*", "*.test.*", "*.spec.*", "test_*.py", "**/test_*.py", "*Test.java", "*Tests.cs",
]

SUBJECT_RE = re.compile(r"^(?P<type>[a-z]+)(\((?P<scope>[^)]*)\))?!?:\s")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def matches(path: str, patterns: list[str]) -> bool:
    name = path.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(name, p) for p in patterns)


def file_kind(path: str) -> str:
    if matches(path, LOCKFILES):
        return "lockfile"
    if matches(path, GENERATED):
        return "generated"
    if matches(path, TESTS):
        return "test"
    return "code"


@dataclass
class FileChange:
    path: str
    status: str
    added: int
    deleted: int
    kind: str
    whitespace_only: bool = False


@dataclass
class Commit:
    sha: str
    subject: str
    type: str | None
    scope: str | None
    files: list[FileChange] = field(default_factory=list)
    logic_lines: int = 0
    test_lines: int = 0
    alerts: list[str] = field(default_factory=list)


def analyse_commit(sha: str) -> Commit:
    subject = git("show", "-s", "--format=%s", sha).strip()
    m = SUBJECT_RE.match(subject)
    ctype = m.group("type") if m else None
    scope = m.group("scope") if m else None
    commit = Commit(sha=sha[:10], subject=subject, type=ctype, scope=scope)

    statuses = {}
    for line in git("show", "--format=", "--name-status", "-M", sha).splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            statuses[parts[-1]] = parts[0]

    numstat_ws = {}
    for line in git("show", "--format=", "--numstat", "-M", "-w", "--ignore-blank-lines", sha).splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            numstat_ws[parts[2]] = parts

    for line in git("show", "--format=", "--numstat", "-M", sha).splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        a, d, path = parts
        added = int(a) if a.isdigit() else 0
        deleted = int(d) if d.isdigit() else 0
        # Chemin de renommage "old => new" ou "dir/{a => b}/f"
        clean = re.sub(r"\{[^}]*=> ([^}]*)\}", r"\1", path).split(" => ")[-1].replace("//", "/")
        ws = numstat_ws.get(path)
        ws_only = bool((added or deleted) and (ws is None or (ws[0] == "0" and ws[1] == "0")))
        fc = FileChange(clean, statuses.get(clean, "M"), added, deleted, file_kind(clean), ws_only)
        commit.files.append(fc)
        changed = 0 if ws_only else added + deleted
        if fc.kind == "code":
            commit.logic_lines += changed
        elif fc.kind == "test":
            commit.test_lines += changed

    if ctype is None:
        commit.alerts.append("pas de type conventionnel dans le message")
    elif ctype not in KNOWN_TYPES:
        commit.alerts.append(f"type inconnu « {ctype} »")

    if ctype in MECHANICAL_TYPES:
        suspicious = [
            f for f in commit.files
            if f.kind == "code" and not f.whitespace_only and not f.status.startswith("R100")
            and (f.added + f.deleted) > 0
        ]
        if ctype == "mech" and suspicious:
            commit.alerts.append(
                "commit `mech` avec du contenu modifié (pas seulement renommage/formatage) : "
                + ", ".join(f.path for f in suspicious[:5])
                + (" …" if len(suspicious) > 5 else "")
                + " — vérifier qu'il n'y a aucune logique"
            )
        # Un commit mécanique ne compte pas dans le budget de review
        commit.logic_lines = 0
        commit.test_lines = 0
    return commit


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    as_json = "--json" in argv
    if not args:
        print(__doc__)
        return 2
    base = args[0]
    head = args[1] if len(args) > 1 else "HEAD"
    shas = git("rev-list", "--reverse", "--no-merges", f"{base}..{head}").split()
    commits = [analyse_commit(s) for s in shas]

    total_logic = sum(c.logic_lines for c in commits)
    total_tests = sum(c.test_lines for c in commits)
    mech_commits = [c for c in commits if c.type in MECHANICAL_TYPES]
    est_mrs = max(1, -(-total_logic // LOGIC_BUDGET_PER_MR)) + (1 if mech_commits else 0)

    if as_json:
        print(json.dumps({
            "base": base, "head": head,
            "total_logic_lines": total_logic, "total_test_lines": total_tests,
            "estimated_mrs": est_mrs,
            "commits": [asdict(c) for c in commits],
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"# Classification {base}..{head}\n")
    print(f"- Commits : {len(commits)} (dont {len(mech_commits)} mécaniques)")
    print(f"- Lignes de logique à relire : **{total_logic}** (+ {total_tests} lignes de tests)")
    print(f"- Estimation : **{est_mrs} MR(s)** (budget {LOGIC_BUDGET_PER_MR} lignes de logique / MR)\n")
    print("| # | sha | type | scope | logique | tests | fichiers | sujet |")
    print("|---|---|---|---|---:|---:|---:|---|")
    for i, c in enumerate(commits, 1):
        print(f"| {i} | {c.sha} | {c.type or '—'} | {c.scope or ''} | {c.logic_lines} | {c.test_lines} | {len(c.files)} | {c.subject} |")
    alerts = [(c, a) for c in commits for a in c.alerts]
    if alerts:
        print("\n## Alertes\n")
        for c, a in alerts:
            print(f"- `{c.sha}` {c.subject} — {a}")
    big = [c for c in commits if c.logic_lines > LOGIC_BUDGET_PER_MR]
    if big:
        print("\n## Commits dépassant à eux seuls le budget d'une MR\n")
        for c in big:
            print(f"- `{c.sha}` {c.subject} — {c.logic_lines} lignes de logique")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
