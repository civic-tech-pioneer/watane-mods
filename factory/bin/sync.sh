#!/bin/sh
# factory/bin/sync.sh <project folder>: writes the factory's copy into a project: the foreman skill,
# the four agents, .claude/factory/ (scripts and process) and .github/workflows/factory-ci.yml.
# Commit the result in that project. The deputy is a user skill and is never copied.
# ponytail: a copy, not a plugin; cloud sessions load no plugins (probes of 2026-11-20). Revisit if they do.
set -eu
F=$(cd "$(dirname "$0")/.." && pwd); P=${1:?usage: sync.sh <project folder>}
mkdir -p "$P/.claude/skills" "$P/.claude/agents" "$P/.github/workflows"
for s in "$F"/skills/*/; do
  s=${s%/}; [ "$(basename "$s")" = deputy ] && continue
  rm -rf "$P/.claude/skills/$(basename "$s")"; cp -R "$s" "$P/.claude/skills/"
done
cp "$F"/agents/*.md "$P/.claude/agents/"  # only the factory's own names: a project's other agents stay
rm -rf "$P/.claude/factory"; mkdir -p "$P/.claude/factory"
cp "$F"/scripts/*.sh "$F/README.md" "$F/implementer.md" "$F/review-lead.md" "$F/config.example.toml" "$P/.claude/factory/"
cp "$F/ci/factory-ci.yml" "$P/.github/workflows/factory-ci.yml"
echo "factory $(git -C "$F" rev-parse --short HEAD)" > "$P/.claude/factory/VERSION"
