#!/bin/sh
# factory/bin/sync-all.sh [--dry-run]: brings every project's factory copy up to date with the
# template on main. For each project in projects.toml that has a copy (.claude/factory/VERSION), it
# runs sync.sh on a fresh clone and, when anything but VERSION changed, pushes branch factory/sync and
# opens a PR (or updates the open one). The deputy merges it like any green PR. It reads main of
# watane-mods and claude-plugin from GitHub, never a local checkout, so unmerged work never spreads.
# --dry-run prints what would change and pushes nothing. The watcher (watch-all.sh) wakes when the
# template changes; running this again is harmless.
set -eu
DRY=; [ "${1:-}" = --dry-run ] && DRY=1
F=$(cd "$(dirname "$0")/.." && pwd)
WM=${WM_REMOTE:-https://github.com/civic-tech-pioneer/watane-mods}
PL=${PLUGIN_REMOTE:-https://github.com/mboogerd/claude-plugin}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
# watane-mods with its history: sync.sh merges each project's CI file from the template it last synced.
git clone -q --filter=blob:none "$WM" "$T/wm"; git clone -q --depth 1 "$PL" "$T/plugin"
NEW=$(git -C "$T/wm" rev-parse --short HEAD)
for U in $(sed -n 's/^remote *= *"\(.*\)"/\1/p' "$F/../projects.toml"); do
  R=${U#https://github.com/}; P=$T/$(echo "$R" | tr / _)
  git clone -q --depth 1 "$U" "$P" || { echo "$R: clone failed"; continue; }
  [ -f "$P/.claude/factory/VERSION" ] || { echo "$R: no factory copy, skipped"; continue; }
  W=$(PLUGIN=$T/plugin sh "$T/wm/factory/bin/sync.sh" "$P" 2>&1 >/dev/null) || true
  [ -z "$W" ] || echo "$R: $W"
  if [ -z "$(git -C "$P" status --porcelain -- . ':!.claude/factory/VERSION')" ]; then
    echo "$R: current"; continue
  fi
  CH=$(git -C "$P" status --porcelain | awk '{ print $2 }' | tr '\n' ' ')
  if [ -n "$DRY" ]; then echo "$R: would sync: $CH"; continue; fi
  BODY="The factory's copy in this repo, brought up to date with watane-mods \`factory/\` at $NEW and claude-plugin main by \`factory/bin/sync-all.sh\`. The project's own steps in factory-ci.yml are kept (a three-way merge from the template it last synced). Changed: $CH${W:+

**Merge by hand:** $W}"
  git -C "$P" checkout -q -b factory/sync && git -C "$P" add -A
  git -C "$P" commit -q -m "factory: sync the copy with watane-mods $NEW

Written by watane-mods factory/bin/sync-all.sh; edit the template there, never this copy."
  git -C "$P" push -q -f origin factory/sync 2>/dev/null
  if N=$(gh pr list -R "$R" --head factory/sync --state open --json number --jq '.[0].number' 2>/dev/null) && [ -n "$N" ]; then
    gh pr edit "$N" -R "$R" --title "factory: sync with the template ($NEW)" --body "$BODY" >/dev/null
    echo "$R: updated PR $N"
  else
    gh pr create -R "$R" --base main --head factory/sync --title "factory: sync with the template ($NEW)" \
      --body "$BODY" | sed "s|^|$R: |"
  fi
done
