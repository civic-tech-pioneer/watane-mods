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
rm -rf "$P/.claude/factory"; mkdir -p "$P/.claude/factory"
cp "$F"/scripts/*.sh "$PLUGIN"/scripts/*.sh "$F/README.md" "$F/implementer.md" "$F/review-lead.md" "$F/config.example.toml" "$P/.claude/factory/"
cp "$F/ci/factory-ci.yml" "$P/.github/workflows/factory-ci.yml"
echo "factory $(git -C "$F" rev-parse --short HEAD) plugin $(git -C "$PLUGIN" rev-parse --short HEAD)" > "$P/.claude/factory/VERSION"
