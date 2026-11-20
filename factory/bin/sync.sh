#!/bin/sh
# factory/bin/sync.sh <project folder>: copies the factory's skills and agents into the project's
# .claude/, where both a local and a cloud session find them. Commit the result in that project.
# ponytail: a copy, not a plugin; cloud sessions load no plugins (probes of 2026-11-20). Revisit if they do.
set -eu
F=$(cd "$(dirname "$0")/.." && pwd); P=${1:?usage: sync.sh <project folder>}
mkdir -p "$P/.claude/skills" "$P/.claude/agents"
for s in "$F"/skills/*/; do s=${s%/}; rm -rf "$P/.claude/skills/$(basename "$s")"; cp -R "$s" "$P/.claude/skills/"; done
if [ -d "$F/agents" ]; then cp "$F"/agents/*.md "$P/.claude/agents/"; fi
echo "factory $(git -C "$F" rev-parse --short HEAD)" > "$P/.claude/factory-version"
