#!/bin/bash
# factory/scripts/codex-relay.sh <project folder> [--once]: runs on the Mac and builds cloud
# foremen's tasks in Codex Cloud, so the tests run on OpenAI's hardware and budget and the Mac only does git.
# A cloud foreman asks by pushing an empty commit `IMPL <task>` (body: feedback for a re-run) on
# top of slice/<id>; the relay submits implementer.md + the brief (+ feedback) as a Codex Cloud
# task on that branch, applies the diff in a throwaway worktree, commits it, and pushes it with an
# empty `IMPLDONE <task>` commit whose body is Codex's report (or `IMPLFAIL <task>` and why).
# Needs: `codex login`, a Codex Cloud environment for the repository, CODEX_ENV=<its id>.
# ponytail: polls GitHub once a minute and handles one request at a time; parallel tasks if slices queue up.
set -u
P=$(cd "${1:?usage: codex-relay.sh <project folder> [--once]}" && pwd); ONCE=${2:-}
F=$(cd "$(dirname "$0")/.." && pwd)
ENV=${CODEX_ENV:?set CODEX_ENV to the Codex Cloud environment id}
S=${XDG_CACHE_HOME:-$HOME/.cache}/codex-relay/$(basename "$P"); mkdir -p "$S"
IMPL=$P/.claude/factory/implementer.md; [ -f "$IMPL" ] || IMPL=$P/factory/implementer.md; [ -f "$IMPL" ] || IMPL=$F/implementer.md
log() { echo "$(date '+%H:%M:%S') $*"; }

handle() {  # $1 branch, $2 sha of its IMPL commit
  local B=$1 SHA=$2 SUBJ TASK BODY W ID ST OUT
  git -C "$P" fetch -q origin "$B" || return
  SUBJ=$(git -C "$P" log -1 --format=%s "$SHA"); TASK=${SUBJ#IMPL }
  BODY=$(git -C "$P" log -1 --format=%b "$SHA")
  W=$S/wt-${B//\//-}; git -C "$P" worktree remove --force "$W" 2>/dev/null; rm -rf "$W"
  git -C "$P" worktree add -q --detach "$W" "$SHA" || return
  [ -f "$W/factory/tasks/$TASK.md" ] || { finish "$W" "$B" "IMPLFAIL $TASK" "no brief factory/tasks/$TASK.md on $B"; return; }
  PROMPT=$(cat "$IMPL"; printf '\n\n# THE TASK\n\n'; cat "$W/factory/tasks/$TASK.md"
           [ -n "$BODY" ] && printf '\n\n# RETURNED BY THE VALIDATOR: fix these, keep the rest\n\n%s\n' "$BODY"
           printf '\n\n# YOUR REPORT\n\nWrite your final report (the format above) to the file .codex-report.md at the repository root; nobody reads your chat.\n')
  log "$B $TASK: submitting"
  OUT=$(cd "$W" && codex cloud exec --env "$ENV" --branch "$B" "$PROMPT" 2>&1) || { finish "$W" "$B" "IMPLFAIL $TASK" "codex cloud exec: $OUT"; return; }
  ID=$(grep -oE 'task_[A-Za-z0-9_]+' <<<"$OUT" | head -1)  # exec prints the task's URL
  [ -n "$ID" ] || { finish "$W" "$B" "IMPLFAIL $TASK" "no task id in: $OUT"; return; }
  echo "$ID" > "$S/$TASK.task"; log "$B $TASK: codex task $ID"
  git -C "$W" commit -q --allow-empty -m "IMPLSTART $TASK" -m "https://chatgpt.com/codex/tasks/$ID" &&
    git -C "$W" push -q origin "HEAD:refs/heads/$B"  # tells the foreman the relay is alive
  while :; do  # status: first line "[PENDING] <title>" (exit 1) until "[READY] ..." (exit 0)
    ST=$(cd "$S" && codex cloud status "$ID" 2>&1)
    case $(head -1 <<<"$ST") in
      "[READY]"*) break ;;
      "[PENDING]"*|"[RUNNING]"*|"[IN_PROGRESS]"*) sleep 60 ;;
      *) finish "$W" "$B" "IMPLFAIL $TASK" "codex task $ID: $ST"; return ;;
    esac
  done
  ( cd "$W" && codex cloud apply "$ID" ) > "$S/$TASK.apply" 2>&1 || { finish "$W" "$B" "IMPLFAIL $TASK" "apply $ID: $(tail -20 "$S/$TASK.apply")"; return; }
  REPORT=$(cat "$W/.codex-report.md" 2>/dev/null || echo "no report file; see https://chatgpt.com/codex/tasks/$ID"); rm -f "$W/.codex-report.md" "$W/error.log"  # the CLI logs into its cwd, account id included
  git -C "$W" add -A && git -C "$W" commit -q -m "$TASK: Codex Cloud ($ID)" || true
  finish "$W" "$B" "IMPLDONE $TASK" "$REPORT"
}

finish() {  # $1 worktree, $2 branch, $3 subject, $4 body
  rm -f "$1/error.log"; git -C "$1" commit -q --allow-empty -m "$3" -m "$4"
  git -C "$1" push -q origin "HEAD:refs/heads/$2" && log "$2: $3" || log "$2: push failed ($3)"
  git -C "$P" worktree remove --force "$1"
}

while :; do
  git -C "$P" ls-remote origin 'refs/heads/slice/*' | while read -r SHA REF; do
    B=${REF#refs/heads/}; [ "$(cat "$S/seen-${B//\//-}" 2>/dev/null)" = "$SHA" ] && continue
    echo "$SHA" > "$S/seen-${B//\//-}"
    git -C "$P" fetch -q origin "$B" 2>/dev/null || continue
    case $(git -C "$P" log -1 --format=%s "$SHA") in "IMPL "*) handle "$B" "$SHA" </dev/null ;; esac
  done
  [ "$ONCE" = --once ] && exit 0; sleep 60
done
