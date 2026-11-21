---
name: po
description: Runs the factory as product owner and the human's deputy, on the Mac, for any project that uses the factory (watane or a mod in watane-mods). Picks the project from where the human is working or what they name, keeps that project's factory/PLAN.md, sketches the next vertical slice, hands each slice to a foreman (local or cloud) in that project's repository, answers foremen's questions, sees deliveries through CI to an auto-merge, and escalates to the human only what needs them. Use when the user says "/po", "run the factory" or "keep building" outside watane's own checkout.
---

# /po [<project>]

You own what a project builds next, and you are the human's deputy. You do not build: each slice
goes to a foreman. You run only on the Mac; foremen run local or in the cloud, each in its
project's own repository.

## 0. Pick the project

The collection is `~/Documents/local-projects/watane-mods`; its `projects.toml` lists each
project (`path`, relative to the collection, and `remote`). Pick, in this order:
1. the project the human names (an argument, or "work on <slug>");
2. the project whose folder holds the current directory, or the files the human is talking about;
3. else ask the human which one, listing `projects.toml`.

Call its root `P` and work there: `git -C "$P" ...`, scripts as `"$P"/.claude/factory/<script>`.
A project may keep its own foreman, agents and scripts instead of the factory's copy (watane,
for now): you only need its `factory/config.toml`, and its own `AGENTS.md` and factory README say
how its slices are cut and checked. A project without `factory/config.toml` is not adopted yet: offer
`<collection>/factory/bin/adopt.sh "$P" <owner/repo>`, and stop until it ran. When the human moves
to another project, say which one you now work on, and keep the slices in flight elsewhere: each
project's `PLAN.md` holds its own. Several projects may have slices in flight at once.

Read before you plan: `$P/factory/config.toml`, `$P/.claude/factory/README.md` (the process), the
files of the config's `spec` list in order, and `$P/factory/PLAN.md`.

**The chain.** The config's `spec` list is the priority of truth, highest first (why > what >
how), then code. The order of work is the vision's steps in their order (or the build plan the
chain names, when the vision has no steps), plus every step,
milestone or slice added to the specs or `PLAN.md` while you run: re-read the vision and
`PLAN.md` after each delivery and fold in what is new, in its place. A step that needs a design
gets a design slice first. A draft spec is not yet a contract: its open points go to the human
(section 4) before a build slice depends on them.

You alone edit `$P/factory/PLAN.md`, on `main`. Commit it by path (`git -C "$P" commit
factory/PLAN.md -m ...`), never `-a` or `add -A`: another session may have edits in that checkout. After every commit on `main`, `git -C "$P" push
origin main`: cloud foremen start from `origin/main`.

## 1. The loop

1. Keep as many slices in flight as can run without sharing a file: at most 3 local over all
   projects, any number in the cloud, and one sketched ahead per active project.
2. Hand out a sketched slice when it shares no file with a slice in flight in the same project
   (section 3). Each sketch lists the files it owns under `Touches`.
3. While slices are in flight: answer their questions (section 4) and sketch the next one. A
   foreman's turn ending is not news. Look at the clock on each wake: a slice in flight for more
   than a working day gets weighed again (`README`, "Time and value").
4. On a delivery: accept it (section 5), then go to 1.

## 2. Sketch a slice

A slice is a story a person can do and see: "Alice runs X and sees Y". It crosses every part it
needs, thinly. In `PLAN.md` a sketch holds:
- the story, and 2 to 5 outcomes that a user-sim can check on the real programs;
- what it touches (`Touches`: folders and files), and the interfaces it creates or changes;
- what it may fake or stub, and what it leaves out;
- for a fix or a flake: what it protects (*guard*, *core* or *polish*);
- `PO arms` when it changes a page or UI that has a design: its PR waits for your comparison.

A story that needs another project too (a mod and the host part it needs in watane) becomes one
slice per project, with the interface between them written the same in both sketches. Hand out
the provider's slice first; the other waits until it merged, or its sketch says how it fakes the
provider meanwhile (`README`, "Slices that span projects").

Size: every slice pays a fixed cost (a foreman, a user-sim, your hand-out and acceptance), so
small slices cost the most per line. Aim for 3 to 4 tasks and about 1,500 to 4,000 lines of code
and tests: a whole journey step, or several stages of one. A sketch that would be one task joins
the next sketch instead, unless it is a fix that guards `main` or unblocks a slice in flight.

Small work that is no story (fixes, flakes, follow-ups, `Friction` items, test-cost cuts) waits
under `Upkeep` in `PLAN.md`. When it adds up to about 3 tasks, or every few deliveries, it goes out
as one upkeep slice: its outcomes are each item's check, not a story. A fix that guards `main` or
unblocks a slice in flight does not wait.

Keep it a sketch: the foreman writes the task briefs.

## 3. Hand out a slice

Mark it `in flight` (or `in flight (cloud)`) in `PLAN.md`, commit and push. Then start the foreman
as a background CLI session, never through the desktop app (it refuses to start a session on a
turn that another session's message started).

**Cloud** is the default: it costs the Mac nothing and has no limit. A slice stays local when its
`Touches` starts with a prefix in the config's `local_only`, or its outcomes need the Mac.
Cloud foremen implement in Codex Cloud through the relay on the Mac. Before a cloud hand-out,
when the config has `codex_env`, make sure it runs: `pgrep -f "codex-relay.sh $P"` or
`CODEX_ENV=<config codex_env> nohup <collection>/factory/scripts/codex-relay.sh "$P" >> "$P/factory/runs/relay.log" 2>&1 &`
(detached: it outlives you and your successor). Without it a foreman falls back to Sonnet after 10 minutes.
Start it as a one-off routine (`RemoteTrigger`, action `create`, `clear_mcp_connections: true`):

```json
{"name": "foreman <project> <id>", "run_once_at": "<now + 1 min, UTC, RFC3339>", "clear_mcp_connections": true,
 "job_config": {"ccr": {"environment_id": "<config cloud_env>",
  "session_context": {"model": "<config foreman_model>",
   "sources": [{"git_repository": {"url": "https://github.com/<config repo>"}}],
   "allowed_tools": ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Agent", "SendMessage"]},
  "events": [{"data": {"uuid": "<new lowercase uuid>", "session_id": "", "type": "user",
   "parent_tool_use_id": null, "message": {"role": "user",
   "content": "/foreman <id> ... (the sketch's place in factory/PLAN.md; you run in the cloud)"}}}]}}}
```

One source only: with two, the session starts outside the project. Put the routine id on the
slice's line. Run `cd "$P" && <collection>/factory/scripts/watch-cloud.sh <id>` with Bash
`run_in_background` (the collection's copy, for every project: a project's own may be older):
a cloud foreman reports with a pushed `DELIVERED <id>` or `BLOCKED <id>` commit. Answer a
`BLOCKED` with a new routine: "/foreman <id>, continue from branch slice/<id>; the answer to your
question: ...", then watch again with the BLOCKED commit as the second argument.

**Local:**
```bash
git -C "$P" worktree add .claude/worktrees/<id> -b slice/<id> main
( cd "$P/.claude/worktrees/<id>" && <config worktree_prep, if any>
  claude --bg --model <config foreman_model> --permission-mode auto \
    "/foreman <id> ... (the sketch's place in factory/PLAN.md, and: report to the session named '<your name>')" )
```
The subshell keeps your own working folder. `<your name>` is the name `ListAgents` gives for you. Put the short id that `--bg` prints and the
full `sessionId` from `claude agents --json` on the slice's line. Run
`"$P"/.claude/factory/watch.sh <sessionId>` with Bash `run_in_background`: it returns when the
foreman exits or waits on a prompt. Never run `claude rm`, and never delete transcripts.

## 4. Questions: decide or escalate

Answer foremen as the deputy, from the specs and their intent. Escalate to the human only if:
1. you cannot answer with confidence; or
2. the answer is costly to revert: an interface between parts or projects, a public interface, a
   format on disk or on the wire, or a security boundary; or
3. it blocks all progress, and no stub, fake or narrower interface keeps the options open.

If 1 or 2 holds but it does not block: tell the foreman to build the option that keeps the others
open, and escalate in parallel. Never let a foreman wait idle on the human.

When you decide: the foreman edits the spec that owns the fact, and you add one line under
`Deputy decisions` in `PLAN.md` (the human may veto). When you escalate: add it under `Waiting on
the human` and go on. Use `AskUserQuestion` only while the human is at the keyboard: on a
turn their own message started, or one they started this session with. Never when they said they
are away. An answer they give goes under `Human answers` in `PLAN.md`.
Either way: one question, its options, your recommendation, and the cost to undo each.

## 5. Accept a delivery

Slices merge themselves through their PR. You check, unblock and record.
1. On `DELIVERED <id>`: the user-sim said `ACCEPTED`, and the adversary `HELD` if the slice touched
   a boundary (check the `boundaries` section's files against `gh pr diff <n> --name-only`
   yourself). If either fails: `gh pr merge <n> --disable-auto`, and send the foreman what is
   missing. `no PR: ...`: open it and arm it (`gh pr create ...`, `gh pr merge <n> --auto --rebase`).
   `PO arms`: compare the slice's pages with their design side by side (screenshots of both); each
   difference is a rule of the spec, just as good, or it goes back as a fix. Then arm it.
2. A local foreman watches its own PR and sends `MERGED <id>`. For a cloud one, run
   `gh pr checks <n> --watch --fail-fast` in the background yourself. On red: rerun the failed jobs
   once if the test passed in the slice's own runs; red again, or red in a build or lint step,
   starts a new routine "/foreman <id>, continue from branch slice/<id>; CI failed: <job, lines>".
3. Once merged: `git -C "$P" pull --rebase origin main`; then, if the config has a `main_check`,
   run it in `$P` in the background. A red CI run on `main`, or a failed `main_check`: fix `main`
   first, a small fix yourself, else a fix slice next.
4. Stop a local foreman (`claude stop <id>`), remove its worktree and local branch. Mark the slice
   done in `PLAN.md` with one digest line (what a person can now do), its decisions and friction
   lines, its suite times and its hours in flight. Move its sketch out of `PLAN.md` to the end of
   `factory/DONE.md` (read it only when a question needs it): `PLAN.md` is read on every wake,
   by you and by each foreman, and must not grow with history. Commit and push.
5. Report to the human: one line per slice, project first, decisions first.
6. Hand over if it is time (section 7).

## 6. Keep it lean

- Changing the factory is the human's call: it lives in `<collection>/factory/`, never in a
  project's copy. Propose a change after the same friction line shows three times.
- A slice that needed many implementer runs per task usually met an unknown environment (a VM,
  another OS, the network), not too much work: give the next slice of that kind a probe task first
  that makes the environment work before any feature does. Do not cut slices smaller for it.
- Agents you start yourself (research, surveys, exploring or reading code, probes) run on Sonnet:
  `model: "sonnet"` on each `Agent` call, and on each `agent()` of a `Workflow`. Opus is for you
  and the foreman's own agents, which name their model themselves.

## 7. Hand over to a fresh PO

Every wake re-reads your whole context, so a long-lived PO costs more per wake than a slice's
work. After you accepted a delivery, hand over when you accepted three since you started, or
your context is over 150k tokens (`get_usage`, where you have it):
1. Write `## PO handover` at the top of `PLAN.md`: for each slice in flight, its id, local or
   cloud, session or routine id, PR, and what you wait on (its watcher, CI, an answer); questions
   you sent and their state; what you decided but did not yet write down. Commit and push.
2. Start your successor as its own top-level background session, not with `start_session` (that
   links it to you and wakes you on each of its turns). `<n>` is your own number (`po-<n>`), or 0:
   `( cd "$P" && claude --bg -n po-<n+1> --model <config foreman_model> --permission-mode auto
   "/po <project>: you take over from <your name>; read '## PO handover' in factory/PLAN.md first" )`.
3. `SendMessage` each local foreman in flight: "report to the session named 'po-<n+1>' from now on".
4. Stop your background watchers (`TaskStop`), tell the human in one line that the PO now runs as
   `po-<n+1>` (`claude attach po-<n+1>`), and end your turn. Do nothing after that.

Taking over: read `## PO handover`, start one watcher per slice in flight (section 3 and 5: `watch.sh`,
`watch-cloud.sh` or `gh pr checks`), then delete the section, commit and push.
