#!/bin/bash
# factory/bin/adopt.sh <project folder> <owner/repo>: sets a project up for the factory, once. Writes
# the copy (sync.sh), a starting factory/config.toml and PLAN.md, the git-ignore lines and the
# SessionStart hook; turns on the repository's auto-merge and branch deletion; adds the ruleset that
# holds main until the `gate` check passes, with an admin bypass for the product owner's own commits.
# Never overwrites a file the project already has. Commit and push in the project afterwards.
set -eu
F=$(cd "$(dirname "$0")/.." && pwd); P=$(cd "${1:?usage: adopt.sh <project folder> <owner/repo>}" && pwd)
REPO=${2:?usage: adopt.sh <project folder> <owner/repo>}
"$F/bin/sync.sh" "$P"
mkdir -p "$P/factory/tasks"
[ -f "$P/factory/config.toml" ] ||
  sed "s|^repo = .*|repo = \"$REPO\"|" "$F/config.example.toml" > "$P/factory/config.toml"
[ -f "$P/factory/PLAN.md" ] || cat > "$P/factory/PLAN.md" <<'PLAN'
# Plan

Kept by the product owner (`/po`). The factory's process: `.claude/factory/README.md`.

## In flight

## Sketched

## Done

## Deputy decisions

## Human answers

## Waiting on the human

## Friction

## Suite time
PLAN
for l in factory/runs/ .claude/worktrees/; do
  grep -qxF "$l" "$P/.gitignore" 2>/dev/null || echo "$l" >> "$P/.gitignore"
done
if [ ! -f "$P/.claude/settings.json" ]; then
  cat > "$P/.claude/settings.json" <<'JSON'
{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/factory/cloud-setup.sh", "timeout": 600 } ] }
    ]
  }
}
JSON
elif ! grep -q cloud-setup.sh "$P/.claude/settings.json"; then
  echo "add the SessionStart hook .claude/factory/cloud-setup.sh to $P/.claude/settings.json by hand" >&2
fi
gh repo edit "$REPO" --enable-auto-merge --delete-branch-on-merge >/dev/null
if ! gh api "repos/$REPO/rulesets" --jq '.[].name' | grep -qx 'main: CI green before merge'; then
  gh api -X POST "repos/$REPO/rulesets" --input - >/dev/null <<'RULES'
{"name": "main: CI green before merge", "target": "branch", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
 "bypass_actors": [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}],
 "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
  {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": false,
   "required_status_checks": [{"context": "gate", "integration_id": 15368}]}}]}
RULES
fi
echo "adopted $P ($REPO): edit factory/config.toml (spec, gate, boundaries), then commit and push."
echo "For local foremen, the human runs \`claude\` once in $P and accepts the trust prompt."
