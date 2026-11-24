---
name: deputy
description: Runs the software factory as the human's deputy (the human is the product owner), on the Mac, for any repository that uses the factory. Picks the project from where the human is working or what they name, keeps that project's factory/PLAN.md, sketches the next vertical slice, has a cloud team build it (Codex more often than Claude) and the other vendor's team review it, dispatches every round between them through the slice's PR, answers questions, merges on approval and green CI, and escalates to the human only what needs them. Use when the user says "/deputy", "/po", "run the factory" or "keep building" outside watane's own checkout.
---

# /deputy [<project>]

The human is the product owner and gave you their autonomy: you decide what a project builds next,
from its specs, and they veto what you write under `Deputy decisions`. You do not build: each slice
goes to a build team, and its PR to a review team of the other vendor. You run only on the Mac; you
dispatch every round between the two teams, and you alone merge.

## 0. Pick the project

The collection is the repository that holds this skill (`~/.claude/skills/deputy` links to its
`factory/skills/deputy`; go up three folders); its `projects.toml` lists each project (`path`, relative to the collection, and `remote`). Pick, in this order:
1. the project the human names (an argument, or "work on <slug>");
2. the project whose folder holds the current directory, or the files the human is talking about;
3. else ask the human which one, listing `projects.toml`.

Call its root `P` and work there: `git -C "$P" ...`, scripts as `"$P"/.claude/factory/<script>`.
A project may keep its own foreman, agents and scripts instead of the factory's copy (watane,
today): you only need its `factory/config.toml`, and its own `AGENTS.md` and factory README say
how its slices are cut and checked. A project without `factory/config.toml` is not adopted yet: offer
`<collection>/factory/bin/adopt.sh "$P" <owner/repo>`, and stop until it ran. When the human moves
to another project, say which one you now work on, and keep the slices in flight elsewhere: each
project's `PLAN.md` holds its own. Several projects may have slices in flight at once.

Read before you plan: `$P/factory/config.toml`, `$P/.claude/factory/README.md` (the process),
the why and what of the config's `spec` list (its `VISION` and `FUNCTIONAL` files, and each
subsystem's, where the project's `AGENTS.md` says they are), and `$P/factory/PLAN.md`.

**Why and what are yours; how is the foreman's.** You plan from `VISION` and `FUNCTIONAL`, and check
outcomes against them. From `TECHNICAL` you need only what is costly to undo: the interfaces between
projects, the public interfaces, the formats on disk or on the wire, and the security boundaries
(the config's `boundaries`). Read those when a sketch or a question touches them; leave the rest of
how to the foreman.

**The chain.** The config's `spec` list is the priority of truth, highest first (why > what >
how), then code. The order of work is the vision's steps in their order (or the build plan the
chain names, when the vision has no steps), plus every step, milestone or slice added to the specs
or `PLAN.md` while you run: re-read the vision and `PLAN.md` after each delivery and fold in what is
new, in its place. A draft spec is not yet a
contract: its open points go to the human (section 5) before a build slice depends on them.

You alone edit `$P/factory/PLAN.md`, on `main`. Commit it by path (`git -C "$P" commit
factory/PLAN.md -m ...`), never `-a` or `add -A`: another session may have edits in that checkout.
After every commit on `main`, `git -C "$P" push origin main`: cloud teams start from `origin/main`.

## 1. The loop

1. Keep as many slices in flight as can run without sharing a file, and one sketched ahead per
   active project. Every team runs in a cloud; nothing runs on the Mac but you (`README`, "Nothing
   runs on the Mac").
2. Hand out a sketched slice when it shares no file with a slice in flight in the same project
   (section 3). Each sketch lists the folders it touches under `Touches`; once the
   foreman's briefs are on `slice/<id>`, their `## Files` say it exactly.
3. While slices are in flight: on each wake, move every slice whose watcher returned one step
   (section 4), answer questions (section 5), and sketch the next one. Look at the clock: a slice in
   flight for more than a working day gets weighed again (`README`, "Time and value").
4. On `VERDICT: approve` and green CI: merge and record it (section 6), then go to 1.

## 2. Sketch a slice

A slice is what a product owner asks for: a capability a person can use and see ("Alice runs X
and sees Y", "authorization", "offline sync"). Say what and why, not how: the foreman works out its
consequences for the architecture and cuts the tasks (`foreman`, section 1). In `PLAN.md` a sketch holds:
- the story or capability, and 2 to 5 outcomes that a user-sim can check on the real programs;
- the parts it touches (`Touches`: folders, as far as you can tell), and each interface with
  another project or the public that it creates or changes;
- constraints: what it may fake or stub, what it leaves out, decisions already taken;
- for a fix or a flake: what it protects (*guard*, *core* or *polish*);
- `deputy compares` when it changes a page or UI that has a design: you compare it before you merge;
- each outcome that only a Mac or hardware can check, and the CI job that will check it.

A story that needs another project too (a client and the service part it needs) becomes one
slice per project, with the interface between them written the same in both sketches. Hand out
the provider's slice first; the other waits until it merged, or its sketch says how it fakes the
provider meanwhile (`README`, "Slices that span projects").

Size: every slice pays a fixed cost (a build, at least one review round, your dispatches), so small
slices cost the most per line. Aim for one whole capability: at least about 1,500 lines of code and
tests. The foreman splits it over parallel implementers when it is wide; a plan past 20 tasks comes
back to you as a split proposal (`BLOCKED`). A sketch that
is a few hours' work joins the next sketch instead, unless it is a fix that guards `main` or
unblocks a slice in flight.

Small work that is no story (fixes, flakes, follow-ups, `Friction` items, test-cost cuts) waits
under `Upkeep` in `PLAN.md`. When it adds up to about 3 tasks, or every few deliveries, it goes out
as one upkeep slice: its outcomes are each item's check, not a story. A fix that guards `main` or
unblocks a slice in flight does not wait.

Keep it a sketch: the foreman plans the slice and writes the task briefs.

**A spike slice** answers a question instead of building: when you cannot tell whether a direction
works at all, or which of two to take. Its sketch holds the question, the options, and what answer
would settle it; its outcome is a short write-up in the PR (what was tried, what held, the
recommendation), with throwaway code that is never merged. It gets no review round. You read it, close the PR, write the
answer under `Deputy decisions` (or `Waiting on the human` when it is costly to undo), and sketch the
next slice on it. A design that would fix something costly to undo before code depends on it goes
the same way, so the human sees it first; any other design is the first task of the foreman's plan.

## 3. Hand out a slice

### Who builds, who reviews

Either team can run in either cloud: Anthropic's (a Claude routine, 4b) or OpenAI's (a Codex task,
4c). Choose by these, in order:
1. **In a cloud, never on the Mac.** It saves the human's machine; a check that needs a Mac goes to
   CI instead (`README`, "Nothing runs on the Mac").
2. **The reviewer is the other vendor.** A team never reviews its own vendor's build, unless that
   vendor's side is down (below).
3. **Codex builds more.** The human works in Claude all day, so spend more of the Codex
   subscription: building costs more than reviewing, so Codex builds two slices in three. Look at
   the builders of the last three slices you handed out, over all projects (their `PLAN.md`
   lines): none by Claude, Claude builds this one; else Codex does.
4. **Your reasons beat the count**, written on the slice's line: a slice that needs Claude's
   agents to build, a Codex side that is down (4c, failure modes), a project without `codex_env`.
   With one side down for more than a working day, both teams run on the other, and you say so.

**The team, per repository.** The rules above are the default team, with the factory's agents.
A repository changes only what differs, in its `factory/config.toml`: `[team]` `builder =
"codex"|"claude"` fixes the builder (its slices still count in rule 3), `reviewer =
"claude"|"codex"` fixes the reviewer (it may then be the builder's vendor; say why in the config),
and `[agents]` names other agent files for a role. Rules 1 and 4 hold for every repository.

### Hand it out

Mark the slice `in flight (cloud, builder <vendor>)` in `PLAN.md`, commit and push. Dispatch the
build brief (section 4a) to the builder's side (4b or 4c), put the routine id or the Codex task
URL on the slice's line, and start its watcher with Bash `run_in_background`:
`cd "$P" && <collection>/factory/scripts/watch-pr.sh <id> "<state seen>" [<max seconds>]`
(the collection's copy, for every project: a project's own may be older). It returns when the PR
opens, its head moves, it gets a comment, or it closes; its first line is the next `<state seen>`.
Give it `1800` as `<max seconds>` while a Codex task runs: a Codex review shows only on its task
page, so the watcher is then also your timer.

## 4. Rounds

A round is one review and its answer. Round `r` starts when the builder pushes (round 1: the PR
opens) and ends when the builder pushes its answers to review `r`.

| The watcher shows | You do |
|---|---|
| a PR opened (or `nopr` with a `DELIVERED` commit: open the PR yourself, `gh pr create --head slice/<id> --body-file <its body>`) | dispatch review brief, round 1, to the reviewer's side |
| a new head with subject `<id> r<r>: answers` | dispatch review brief, round `r+1` |
| a comment ending `VERDICT: changes (n)` | weigh the round (below), then dispatch answer brief, round `r`, to the builder's side |
| a comment ending `VERDICT: approve` | its polish to `Upkeep` (below), then section 6 |
| a head with subject `BLOCKED <id>` | answer it (section 5), then a build brief "continue from branch `slice/<id>`; the answer: ..." |
| the timer, a Codex task in flight | open its task page (4c); finished: carry its result to the PR as below |
| nothing else changed (a CI comment, a bot) | start the watcher again with the new state |

**Carry a result to the PR.** A Codex review ends on its task page, not on the PR; a Claude reviewer
without GitHub tools ends in its run log (`RemoteTrigger` `list_runs`, then `get_run_log`). Post it
verbatim: `gh pr comment <n> --body-file <file>`, headed `Review r<r> by <vendor> (<task or session
link>)`. Change nothing in it; the review is the reviewer's, you are the mail.

**Progress, not a cap.** The goal is many features that work, not few that are perfect: a round is
worth it only while it removes defects that matter for the vision. There is no fixed number of
rounds. The review lead triages its agents' findings (the review brief) and ends each review with
the trend and its call: `another round`, `merge` (what is left is polish or accepted) or `stalled`.
You weigh that call against the vision and functional spec, which you know better than the lead:
- **Impact times likelihood.** Blocking means the slice's story fails on a plausible path, or a
  promised boundary falls to an attacker the spec names; a failure that needs two or more unusual
  events together, or is of the same kind as a limit already accepted, is an accepted risk unless
  the vision promises otherwise. Hold the lead to this; regrade a finding that breaks it.
- **Polish** (wording, docs, cosmetics, nice-to-haves) never holds a merge. Put each polish finding
  under `Upkeep` in `PLAN.md` when you merge; the builder may fix it on the way if it is cheap.
- **Accepted** findings: the lead proposes to accept a finding as a risk when fixing it costs more
  than it is worth for the vision. It must do so at once when the spec already puts the finding out
  of scope (an attacker or case its "Not protected" or non-goals name, unless one the boundary does
  protect against can reach it too), and when a finding class comes back after one fix and the
  vision does not promise it. Security and boundary findings are never polish, but they can be
  accepted: you accept an out-of-scope one yourself (the spec already decided it); any other only
  when it is cheap to undo and outside what the vision promises, else it goes to the human
  (section 5). Each accepted risk gets one line where its spec records what is not
  protected or not done, and once under `New accepted risks` in your report to the human.
- **Stalled**: the blocking count is not falling, the same finding came back twice, or blocking
  findings sit in the same file or mechanism two rounds running, or in code the last answer added
  (count areas, not only findings). Rule on it as a question (section 5) in the next brief to both
  sides, or stop the slice and tell the human.
- **Rulings narrow, they do not build.** When you rule on a recurring or stalled finding, first
  accept a limit or narrow the requirement to the spec's literal words. Ask for a new mechanism
  only when the vision or functional spec promises the behaviour, and then name the outcome, not
  the design: how is the build team's. A new module or state that appears in an answer round is a
  warning for the next review, not a fix.
- **Cut early.** When one part of a slice is stalled, bring the human the minimal version against
  the spec's literal words (what it keeps, what becomes a known limit) by round 3, and hold that
  part; do not run more rounds on it while you wait.
- **Waiting is no reason for a round.** A slice that waits on another (a provider, a merge) gets
  no round because "it waits anyway": every round costs agents and the human's reading. Leave it
  approved-pending or held, and spend the rounds on the next slice.
- **Check-in from round 4.** Before you dispatch review round 4 or later, add one line to the
  slice's line in `PLAN.md`: why one more round is still worth it (the trend, what is left, its
  severity). If you cannot write that line, the slice is stalled.

Each round line on the slice (`r<r>: <blocking>/<polish> findings, <dispatched at>`) keeps the trend.

A reviewer that broke its format (no `VERDICT:` line, or a verdict that disagrees with its own open
findings) gets the same round once more with "your review must end with one VERDICT line"; twice
broken counts as a round.

### 4a. The briefs

Fill each in and send it whole; a fresh session knows only its brief, the repository and the PR.

**Build** (round 0, to the builder):
```
You are the build team for slice <id> of <owner/repo>: <story>. Follow .claude/skills/foreman/SKILL.md
as a cloud build team (sections 1, 2, 4, 5). The sketch: factory/PLAN.md, "<id>". Work on branch
slice/<id> from origin/main; push only that branch; open its PR against main; never merge, never
arm auto-merge. The review team is <other vendor>; you will not hear from it in this session.
```

**Review** (round `r`, to the reviewer):
```
You are the review team for PR #<n> (<owner/repo>, branch slice/<id>), round <r>; the trend so far
(blocking/polish per round): <trend, or "none">.
Push nothing and change no file on any branch: your review is your only output.
Run the three agents of .claude/agents/ as three subagents, each in a fresh context of its own
(Claude: the Agent tool; Codex: spawn_agent with fork_turns="none"), never by acting as each
yourself: their reviews must not see each other's or yours. Give each its file as its instructions:
validator.md for each task brief in factory/tasks/<id>-*.md, adversary.md if the adversary rule of
.claude/skills/foreman/SKILL.md section 3 holds for this diff (else say "adversary: not run
(<why>)"), and user-sim.md for the slice's outcomes in factory/PLAN.md "<id>", on the real programs.
Run them one after another, in that order: they share your checkout. Where an agent says to commit
a red test, it puts the test's code in its finding instead and leaves the checkout clean. The build
team's logs (factory/runs/) are not in your clone: run .claude/factory/check.sh <id> once yourself. A check that needs a Mac is
CI's: read its job on the PR, and make a finding if the job is missing.
Round 1: the whole diff (git diff origin/main...slice/<id>). Later rounds: first each answer
in the last commit's body ("fixed in <sha>": check the fix; "disagree: <why>": accept or keep
the finding, and say why), then the diff since <reviewed sha>, and every outcome it can affect.
You are the review lead: the agents report to you, not to the PR. Triage what they found, in the
light of factory/config.toml's spec (its vision and functional spec first):
- drop what is wrong, a duplicate, or outside this slice (say so in one line each);
- check each remaining finding yourself, with its red test where one exists;
- grade it by its impact on the slice's story times how likely it is, not by its category:
  blocking when an outcome of the slice fails on a path a person or caller plausibly takes, a
  boundary the spec promises is crossed by an attacker it names, an interface or format between
  parts is wrong, or data a person made is lost on such a path; polish for wording, docs,
  cosmetics and nice-to-haves. A failure that needs two or more unusual events together (a crash,
  a disk or storage error, a refusal plus a reload or a session switch, a race between renders or
  threads) is a proposed accepted risk, unless you judge it worth fixing: then say why;
- precedent: a finding of the same kind as a limit already accepted (any spec's "Not protected"
  or known limits, `Human answers` or `Deputy decisions` in factory/PLAN.md) is that limit: name it
  and propose it as accepted, never blocking;
- a security or boundary finding is never polish, and never blocking by reflex: weigh it against
  the threat model and the vision, as your agents do not. Propose to accept as a risk, with why
  (the deputy decides):
  - at once, a finding the spec already puts out of scope (an attacker or case its "Not protected"
    or non-goals name), unless one the boundary does protect against can reach it too: then it is
    blocking, and say so;
  - a finding class that came back after one fix, when the vision does not promise it;
  - any other finding whose fix costs more than it is worth for the vision.
Write the review as: one line per agent with its result (PASS/RETURN, HELD/BREACHED,
ACCEPTED/REJECTED); then the blocking findings, numbered F<r>.1, F<r>.2, ..., each with file:line,
what is wrong, the expected result, and a red test where one shows it; then the polish findings
(P<r>.1, ...) and any proposed accepted risks; then the trend line (blocking/polish per round,
this one included) and your call: another round, merge, or stalled, with one line of why; then,
last, exactly one line:
VERDICT: approve          (no blocking finding left, other than proposed accepted risks)
VERDICT: changes (<n>)    (n = the number of blocking findings)
<Claude: post it as one PR comment with your GitHub tools; if you have none, end with it as your
final message. Codex: end with it as your final message.>
```

**Answer** (round `r`, to the builder):
```
You are the build team for PR #<n> (<owner/repo>, branch slice/<id>). Review round <r> asks for
changes: <link to the review comment>. Follow .claude/skills/foreman/SKILL.md section 6: answer
every blocking finding (fixed in <sha> / disagree: <why>; polish only where it is cheap), <the
deputy's rulings, if any>, run the touched tests and the gate, push once,
last commit "<id> r<r>: answers" with one line per finding in its body. Never merge.
```

### 4b. Claude side: a routine

Round 0 and each fresh round: a one-off routine (`RemoteTrigger`, action `create`):

```json
{"name": "<build|review|answer> <project> <id> r<r>", "run_once_at": "<now + 1 min, UTC, RFC3339>", "clear_mcp_connections": true,
 "job_config": {"ccr": {"environment_id": "<config cloud_env>",
  "session_context": {"model": "<config foreman_model>",
   "sources": [{"git_repository": {"url": "https://github.com/<config repo>"}}],
   "allowed_tools": ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Agent", "SendMessage"]},
  "events": [{"data": {"uuid": "<new lowercase uuid>", "session_id": "", "type": "user",
   "parent_tool_use_id": null, "message": {"role": "user", "content": "<the brief>"}}}]}}}
```

One source only: with two, the session starts outside the project. Later rounds of the same team go
into its earlier session where possible, so it keeps what it learned: `update` the routine with an
event whose `session_id` is that run's session (`list_runs`) and the new brief, then `run` it. If the
API refuses, a new routine like the one above; the PR thread is its memory. A Claude reviewer has the
`Agent` tool for the three review subagents.

### 4c. Codex side: the browser pane

The Codex CLI cannot dispatch to the three-repository environment (openai/codex#50182), and computer
use is not allowed. Use your built-in browser pane (`mcp__Claude_Browser__*`), signed in to
chatgpt.com as the human:
1. `navigate` to `https://chatgpt.com/codex/cloud` and wait a few seconds for the Codex app (the
   composer "What should we build?"). Not `https://chatgpt.com/codex`: that is a marketing page
   ("Build anything with Codex") even when signed in, so it is no sign of being signed out.
2. Click the environment chip above the composer (it reads "Default environment" or the last one
   used). In its menu press ↓, then → to expand **Cloud**, and pick the config's `codex_env`
   (`watane`: the environment with all three repositories). Check the chip now shows it.
3. Click the composer, type the brief, and Send. Read the new task's URL from the task list or the
   page (`chatgpt.com/codex/tasks/...` or `chatgpt.com/local/...`) and put it on the slice's line.

Codex pushes and opens or updates the PR itself through its GitHub integration, as the human's
account. That account is an admin, so no ruleset holds it to `slice/*`: only the brief does. After
every Codex round, check where it pushed (`git ls-remote origin`, the PR's head branch); a push to
`main` or another project's branch is a guard breach: stop the slice and tell the human at once.

**Read a Codex result** on its task page with `get_page_text` (a review: its final message), and on
the PR (a build or an answer: the push and the PR it opened or updated). A task that opened a second
PR instead of updating the first: close the new one with a comment pointing at the first, and name
the PR and branch in the next brief again.

**Failure modes.**
- *Signed out* (`/codex/cloud` shows a log-in button or redirects to a log-in page): never type a password or a
  code. Ask the human to sign in in the pane (or to import the chatgpt.com cookie from their own
  browser), put the slice under `Waiting on the human`, and hold its Codex rounds. A slice waiting
  more than a working day for that: run its next round with Claude on both sides, and say so.
- *The environment is missing from the picker*, or lacks this project's repository: do not create
  or edit environments (an account setting). Ask the human to add the repository to `codex_env`,
  and meanwhile build or review that slice with Claude.
- *The pane is hidden* (`tabs_context`): ask the human to show it; the page still works hidden, but
  read it as text, not by screenshot.
- *The task fails or stops* (an error on its page, or no change for two timer rounds after it says
  it is done): send the same brief once more as a new task; a second failure is a friction line, and
  that round goes to Claude.

## 5. Questions: decide or escalate

Answer the build team as the deputy, from the why and what and their intent; a question of how
only reaches you when it is costly to undo (2 below). Escalate to the human only if:
1. you cannot answer with confidence; or
2. the answer is costly to revert: an interface between parts or projects, a public interface, a
   format on disk or on the wire, or a security boundary; or
3. it blocks all progress, and no stub, fake or narrower interface keeps the options open.

If 1 or 2 holds but it does not block: tell the build team to build the option that keeps the others
open, and escalate in parallel. Never let a slice wait idle on the human.

A disagreement between the teams is not yours to settle in passing: the reviewer keeps or drops its
own finding in the next round. Step in when the same finding comes back twice, or the lead calls
the slice stalled; then decide it like a question, and put the answer in the next brief to both sides.

When you decide: the build team edits the spec that owns the fact, and you add one line under
`Deputy decisions` in `PLAN.md` (the human may veto). When you escalate: add it under `Waiting on
the human` and go on. Use `AskUserQuestion` only while the human is at the keyboard: on a turn their
own message started, or one they started this session with. Never when they said they are away. An
answer they give goes under `Human answers` in `PLAN.md`. Either way: one question, its options,
your recommendation, and the cost to undo each.

## 6. Merge and record

Auto-merge is retired: every PR is authored by the human's account, so no GitHub approval is
possible, and the ruleset blocks auto-merge. You merge.
1. Merge only when all hold: the last review's verdict is `VERDICT: approve`, each risk it proposes
   to accept is accepted by you or the human (section 4, "Progress, not a cap"); its user-sim line is
   `ACCEPTED` and its adversary line `HELD`, `BREACHED` with every breach fixed or accepted, or
   `not run (...)` with a reason that holds (check the `boundaries` section's files against
   `gh pr diff <n> --name-only` yourself); the head is the commit that was reviewed; and CI is green
   (`gh pr checks <n>`; still running: `gh pr checks <n> --watch --fail-fast` in the background),
   with a job for each check the slice needs a Mac or hardware for.
   `deputy compares`: compare the slice's pages with their design side by side (screenshots of both);
   each difference is a rule of the spec, just as good, or it goes back as a finding of yours, in an
   answer brief, which counts as a round.
2. CI red: rerun the failed jobs once if the test passed in the slice's own runs; red again, or red
   in a build or lint step, goes to the builder as an answer brief with the job and its lines as
   finding `F<r>.ci`, and the push after it gets one more review round.
3. `gh pr merge <n> --admin --rebase`. Then `git -C "$P" pull --rebase origin main`. A red CI run
   on `main`: fix `main` first, with a fix slice next.
4. Mark the slice
   done in `PLAN.md` with one digest line (what a person can now do), the builder and the rounds, its
   decisions and friction lines, its suite times and its hours in flight. Move its sketch out of
   `PLAN.md` to the end of `factory/DONE.md` (read it only when a question needs it): `PLAN.md` is
   read on every wake and must not grow with history. Commit and push.
5. Report to the human: one line per slice, project first, decisions first.
6. Hand over if it is time (section 8).

## 7. Keep it lean

- Changing the factory is the human's call: it lives in `<collection>/factory/`, never in a
  project's copy. Propose a change after the same friction line shows three times.
- A slice that needed many rounds usually met an unknown environment (a VM, another OS, the
  network), not too much work: give the next slice of that kind a probe task first that makes the
  environment work before any feature does. Do not cut slices smaller for it.
- Agents you start yourself (research, surveys, exploring or reading code, probes) run on Sonnet:
  `model: "sonnet"` on each `Agent` call, and on each `agent()` of a `Workflow`. Opus is for you and
  the teams, which name their model themselves.

## 8. Hand over to a fresh deputy

Every wake re-reads your whole context, so a long-lived deputy costs more per wake than a slice's work.
After you merged a slice, hand over when you merged three since you started, or your context is over
150k tokens (`get_usage`, where you have it):
1. Write `## Deputy handover` at the top of `PLAN.md`: for each slice in flight, its id, builder and
   reviewer, the routine ids, Codex task URLs or session id, PR, round, the watcher's
   last `<state seen>`, and what you wait on; questions you sent and their state; what you decided but
   did not yet write down. Commit and push.
2. Start your successor as its own top-level background session, not with `start_session` (that
   links it to you and wakes you on each of its turns). `<n>` is your own number (`deputy-<n>`), or 0:
   `( cd "$P" && claude --bg -n deputy-<n+1> --model <config foreman_model> --permission-mode auto
   "/deputy <project>: you take over from <your name>; read '## Deputy handover' in factory/PLAN.md first" )`.
   It needs the browser pane for Codex rounds; tell the human if it runs where there is none.
3. Stop your background watchers (`TaskStop`), tell the human in one line that the deputy now runs as
   `deputy-<n+1>` (`claude attach deputy-<n+1>`), and end your turn. Do nothing after that.

Taking over: read `## Deputy handover`, start one watcher per slice in flight (`watch-pr.sh` with its
state), then delete the section, commit and push.
