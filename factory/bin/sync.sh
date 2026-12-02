#!/bin/sh
# factory/bin/sync.sh <project folder>: writes the factory's copy into a project: the foreman and spec
# skills, the four agents, .claude/factory/ (scripts and process) and .github/workflows/factory-ci.yml.
# Commit the result in that project. The skills and spec scripts live in the personal plugin repo
# (github.com/mboogerd/claude-plugin); PLUGIN points at a checkout, by default a sibling of watane-mods.
# The deputy and decompose are Mac-only user skills there and are never copied.
# ponytail: a copy, not a plugin; cloud sessions load no plugins (probes of 2026-11-20). Revisit if they do.
set -eu
F=$(cd "$(dirname "$0")/.." && pwd); P=${1:?usage: sync.sh <project folder>}
PLUGIN=${PLUGIN:-$F/../../claude-plugin}
[ -d "$PLUGIN/skills/foreman" ] || { echo "sync.sh: no plugin checkout at $PLUGIN (set PLUGIN)" >&2; exit 2; }
mkdir -p "$P/.claude/skills" "$P/.claude/agents" "$P/.github/workflows"
for s in foreman spec-adopt spec-change spec-check; do
  rm -rf "$P/.claude/skills/$s"; cp -R "$PLUGIN/skills/$s" "$P/.claude/skills/"
done
cp "$F"/agents/*.md "$P/.claude/agents/"  # only the factory's own names: a project's other agents stay
OLDV=$(cat "$P/.claude/factory/VERSION" 2>/dev/null) || OLDV=
rm -rf "$P/.claude/factory"; mkdir -p "$P/.claude/factory"
[ -z "$OLDV" ] || echo "$OLDV" >"$P/.claude/factory/VERSION.old"
cp "$F"/scripts/*.sh "$PLUGIN"/scripts/*.sh "$F/README.md" "$F/implementer.md" "$F/review-lead.md" "$F/config.example.toml" "$P/.claude/factory/"
# factory-ci.yml may hold the project's own steps (sibling checkouts, a browser): the template's change
# since the last sync is merged into it (git merge-file), never written over it. On a conflict the
# project's file stays, `ci` in VERSION keeps the old base, and the conflict is printed to stderr.
CI=$P/.github/workflows/factory-ci.yml NOW=$(git -C "$F" rev-parse --short HEAD)
BASE=$(awk '{ b = $2; for (i = 1; i < NF; i++) if ($i == "ci") b = $(i + 1); print b }' \
  "$P/.claude/factory/VERSION.old" 2>/dev/null) || BASE=
KEEP=$NOW
if [ ! -f "$CI" ] || cmp -s "$CI" "$F/ci/factory-ci.yml"; then
  cp "$F/ci/factory-ci.yml" "$CI"
elif [ -n "$BASE" ] && git -C "$F" show "$BASE:factory/ci/factory-ci.yml" >"$P/.ci-base" 2>/dev/null; then
  cp "$CI" "$P/.ci-mine"
  if git merge-file -q "$P/.ci-mine" "$P/.ci-base" "$F/ci/factory-ci.yml"; then cp "$P/.ci-mine" "$CI"; else
    KEEP=$BASE; echo "sync.sh: factory-ci.yml: the project's own steps conflict with the template's change since $BASE; kept the project's file: merge it by hand" >&2
  fi
else
  KEEP=${BASE:-none}; echo "sync.sh: factory-ci.yml differs from the template and has no recorded base; kept the project's file: merge it by hand" >&2
fi
rm -f "$P/.ci-base" "$P/.ci-mine" "$P/.claude/factory/VERSION.old"
echo "factory $NOW plugin $(git -C "$PLUGIN" rev-parse --short HEAD) ci $KEEP" > "$P/.claude/factory/VERSION"
