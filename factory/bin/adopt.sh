#!/bin/bash
# factory/bin/adopt.sh <project folder> <owner/repo>: sets a project up for the factory, once. Writes
# the copy (sync.sh), a starting factory/config.toml and PLAN.md, the git-ignore lines and the
# SessionStart hook; turns on branch deletion on merge and auto-merge; adds watane's guardrails: the
# ruleset that holds main until the `gate` check passes, with no bypass (plan commits go as plan/* PRs),
# the one that keeps other pushers on slice/*, the one that guards release tags v*, and the factory's
# issue labels (upkeep, guard, core, polish, flaky, evidence, spec).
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

Kept by the deputy (`/deputy`). The factory's process: `.claude/factory/README.md`.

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
gh repo edit "$REPO" --delete-branch-on-merge --enable-auto-merge >/dev/null
have=$(gh api "repos/$REPO/rulesets" --jq '.[].name')
rule() { printf '%s\n' "$have" | grep -qxF "$1" || gh api -X POST "repos/$REPO/rulesets" --input - >/dev/null; }
rule 'main: CI green before merge' <<'RULES'
{"name": "main: CI green before merge", "target": "branch", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}, "bypass_actors": [],
 "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
  {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": false,
   "required_status_checks": [{"context": "gate", "integration_id": 15368}]}}]}
RULES
rule 'codex-push: only slice/* without bypass' <<'RULES'
{"name": "codex-push: only slice/* without bypass", "target": "branch", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["~ALL"], "exclude": ["refs/heads/slice/**", "~DEFAULT_BRANCH"]}},
 "bypass_actors": [{"actor_type": "OrganizationAdmin", "bypass_mode": "always"},
  {"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"},
  {"actor_id": 1236702, "actor_type": "Integration", "bypass_mode": "always"}],
 "rules": [{"type": "creation"}, {"type": "update"}, {"type": "deletion"}]}
RULES
rule 'release tags v*' <<'RULES'
{"name": "release tags v*", "target": "tag", "enforcement": "active",
 "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
 "bypass_actors": [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}],
 "rules": [{"type": "creation"}, {"type": "update"}, {"type": "deletion"}]}
RULES
while IFS='|' read -r n c d; do gh label create "$n" -R "$REPO" --color "$c" --description "$d" --force >/dev/null; done <<'LABELS'
upkeep|0E8A16|Small work for an upkeep slice
guard|D93F0B|Protects authorization, consent, signatures, isolation or data
core|1D76DB|Something a person relies on
polish|C5DEF5|Wording, docs, tests, cosmetics
flaky|B60205|Failed, then passed on the same commit (CI)
evidence|FBCA04|Evidence for a blocked claim
spec|5319E7|A question for the spec, not a fix
LABELS
echo "adopted $P ($REPO): edit factory/config.toml (spec, gate, boundaries), then commit and push."
