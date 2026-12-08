# async-first: component-model futures and streams, and durable workflows

Ledger of the decompose skill (sole writer). Drafted by the session that wrote watane's design S434
([watane#523](https://github.com/civic-tech-pioneer/watane/pull/523)) as
[watane-mods#43](https://github.com/civic-tech-pioneer/watane-mods/pull/43); adopted with changes by
decompose on 2026-12-08 (Decisions). Projects: watane, agentic-harness, system-one, deliberation,
attitudes, rating, ranking, context-editor, blog-based; vault for the release only. gateway is
collective-stack's ST7b and builds on this initiative's A4 (Decisions).

## Intent

2026-12-08, the human, in the sync session (watane `spec/LOG.md`, [watane#521](https://github.com/civic-tech-pioneer/watane/pull/521)),
on system-one's 24-hour retention and the per-call limits:

> I would very much like to stick to an idiomatic Rust/WASI style of communication and not put something custom next to it if we don't need to.

> On hindsight, this stuff was a bit premature. They are interesting features, but we may assume that the installation itself is an acceptance of risks. We can add extra protective features, but we have to consider the costs and benefits. A mod that is ill behaved can easily be killed off as a process and uninstalled. Should we complicate all mod integrations for these reasons?

> Sure, but we can kill Watane, it's not like we have never had to deal with runaway processes in OSes

> I don't mind to keep it, but it shouldn't complicate the overal async design. It's async design first, then safety can come after.

> I would prefer it if we can disregard this even for now. Because we will keep dragging these features around. I have to understand first how they could (needlessly) complicate our code

> I'm just more generally looking into keeping the host as lean as possible

> we don't need durable workflow steps for everything. We should just have the option to make durable workflows.

> I feel like this is a rather big re-design. And I want it to be done properly.

On the staged V5: "That is fair. Alternatively, we can make the vision also staggered. E.g. it is our
ambition to have mods be safe in use, and we will offer tools to manage risk appetite. Initially that
is grants that provide a certain level of protection within the system, but leaves part of it
outside. In the future that might be additional mechanisms that bound execution and/or resources."
Then "LGTM, proceed"; on the trade-off: "I like it!".

On workflows across mods: "I imagine that I will want to exchange workflows also across mods. Which
options allow that possibility?", then, on a library in each mod plus one shared workflow interface
and a runner mod later: "LGTM, proceed".

On the limits (O-1): "Remove fuel and time, keep memory."

The human's answers on the design, 2026-12-08: "Yes, option (a)" (component-model async on in the
host core after the probe, [watane#526](https://github.com/civic-tech-pioneer/watane/issues/526));
"Yes, edit it" (gateway's VISION, [watane#527](https://github.com/civic-tech-pioneer/watane/issues/527),
done in [gateway#2](https://github.com/civic-tech-pioneer/gateway/pull/2)); "lgtm" on C1 to C11, no
veto ([watane#528](https://github.com/civic-tech-pioneer/watane/issues/528)).

## Stories

Each demo runs on a watane build from main with `watane:host@0.2.0` and the mods from their
migration branches; the integrated demo stays pinned to the last 0.1.0 release until AF5.

| rank | story | demo | demand it builds | status |
|---|---|---|---|---|
| 1 | AF1: Alice watches an agent session live in the console and answers its ask | the console in the kernel's page on a real install | watane A0 to A5 (demand 5), agentic-harness M2 (4) | agreed 2026-12-08; A0 in flight (in S433) |
| 2 | AF4: Alice follows another writer and sees which of her posts have fallen behind their sources | blog-based's page on a real install | watane A0 to A5 (5), blog-based M5 (2) | agreed 2026-12-08; waits on A4, A5 |
| 3 | AF3: Bo opens a question in deliberation, closes the page and quits watane mid-round; when he opens watane again the round goes on from its last finished step, and the judge's answer arrives without any polling | deliberation's page on a real install, the app quit and reopened between steps (ST6's demo) | watane A0 to A6, system-one M1 (2), agentic-harness M2 (4), deliberation M4 (2) | agreed 2026-12-08; waits on A6, M1, M2 |
| 4 | AF2: Alice runs agent roles in her apps: rating's agent raters and ranking's comparer agents finish their work, and a context-editor utterance lands its changes; each turn's answer arrives without the app reading in a loop | rating's and ranking's showcase one-click demos, context-editor's page | agentic-harness M2 (4), attitudes M3a (3), rating M3b, ranking M3d, context-editor M3c (2 each) | agreed 2026-12-08; waits on M2 |
| 5 | AF5: Alice updates to the watane release that drops `watane:host@0.1.0`, and every mod of the collection still works | `demo/up.py --check` green on the new release | watane R, every mod's part | agreed 2026-12-08; waits on every part |

Rank (section 3): today every story's first unbuilt feature is A0 (demand 5), so the shorter chain
goes first: AF1 and AF4 (7 parts), AF3 (10), AF2 (11), AF5. Re-rank when A5 is done: then AF1's next
feature is M2 (demand 4) and AF4's is M5 (2). AF4 may start beside AF1 once A5 is done (M5 touches no
part in flight). AF3 and AF2 start once M2 is done.

## Parts

| story | project | part | charter line cited | builds on | fake | status | slices |
|---|---|---|---|---|---|---|---|
| all | watane | A0: component-model async refused explicitly at load, with a test ([watane#513](https://github.com/civic-tech-pioneer/watane/issues/513)). S434 section 6 | owns "a narrow substrate: a runtime that connects mods through typed interfaces" | none | no | in flight: carried by watane's slice S433 (Deputy Rock, 2026-12-08: both edit the host runtime); done when S433 merges | S433 |
| all | watane | A1: the probe of the wasmtime and guest facts S434 rests on (section 6's list), including for C-host2's tests: an awaited export keeps serving the same mod's other calls; dropping a caller's future cancels its task; a host resource moves between stores; `wasi:http` grant checks on exact hostnames, size bounds, a body read in parts and stopped early. Picks the wasmtime release and the guest target | owns "watane stays a thin layer between the operating system and the mods" | A0 (and watane's own S433, fuel and time removed) | no | agreed 2026-12-08 | |
| all | watane | A2: the spec changes from S434 and A1's facts, in every watane document S434 section 8 names; settles O-2 under TC-8; S434 section 5's consumer list gains blog-based (Open questions) | owns "watane adds only the general capabilities that mods cannot provide themselves" | A1 | no | agreed 2026-12-08 | |
| all | watane | A3: the host core on component-model async (the human's option (a), watane#526): one long-lived instance per mod, async exports, `state.commit`, cross-mod pipes and fences, the page adapter. TC-8, F-RUN-3 | owns "a narrow substrate: a runtime that connects mods through typed interfaces" | A2 | no | agreed 2026-12-08 | |
| AF1 to AF5 | watane | A4: the 0.2.0 agent surface: Claude sessions and toolsets as host resources, `agent-access`, account-bound HTTPS with the host keeping the credential, `wasi:http` to granted hosts; host streams and `https-stream` removed. Delivers D-AF1, D-AF3d, D-AF4 | owns "a person can run a stranger's mod without risk to their data, or to the data and authority of their other mods" | A3 | no | agreed 2026-12-08 | |
| AF1 to AF5 | watane | A5: watane-dev: the template, Harness fakes for futures and streams (a body that arrives in parts, a failed read), contract tests for async functions, preview | owns "one host, a desktop app around it, and maker tools" | A3 | no | agreed 2026-12-08 | |
| AF3, AF5 | watane | A6: the optional durable library `watane-durable` and the shared interface `watane:workflow@0.1.0` (C-wf), allowlisted. F-RUN-16. Delivers D-AF3c | owns "watane adds only the general capabilities that mods cannot provide themselves" | A3, A5 | no | agreed 2026-12-08 | |
| AF1, AF2, AF3 | agentic-harness | M2: the kernel, its providers and the console on 0.2.0: sessions, live events to the console, asks and answers, tools, the ChatGPT loop over account-bound HTTPS; its own turn deadline, step cap and Stop (no host time limit); offers C5-async; the mock harness passes C5-async's conformance beside the kernel; no host streams, `https-stream` or defer and resume | owns "the kernel mods:agent with its console"; "the capabilities other mods rely on: sessions, asks, consent, limits, resume, both backends" | A4, A5 | no | agreed 2026-12-08 (round 1 ACCEPT); waits on A4, A5 | |
| AF4 | blog-based | M5: the follower's reads of other writers' posts through the standard HTTP client to the hosts its grant names, the answer awaited; its caps and reading rules kept; its tests on a fake of awaited reads; no host streams, `https-stream` or `stream-sink` | owns "write posts, keep their versions, publish them, follow other writers, and see what has fallen behind its sources" | A4, A5 | no | agreed 2026-12-08 (round 1 ACCEPT); waits on A4, A5 | |
| AF3 | system-one | M1: the judge on 0.2.0 answering D-AF3a: one awaited call, a charge-once record per caller and request key in the mod's own state, its per-caller budgets kept, Jev reached through the host's account until ST7b; C8's contract tests and scripted fake updated first | owns "decision-making models as a capability ... and the typed interfaces other mods call under a grant"; "the contract tests and a scripted fake" | A4, A5 | no | agreed 2026-12-08 (round 1 ACCEPT, NARROW settled); waits on A4, A5 | |
| AF3 | deliberation | M4: a question round's judge and role steps as a durable workflow on 0.2.0: after the app quits mid-round, the round resumes from its last finished step, finished steps not run again, and the page learns on reopen how the round ended; judge through C8-async and roles through C5-async, never polled; timers only for exploration with the page closed; a resumed role step's draft stays a draft until the person confirms it. Done when ST6's demo passes with the page closed and the app quit between steps | owns "argument maps on any subject ... proposer, triage, extractor and facilitator roles; judges as a role" | M1, M2, A6 | no | agreed 2026-12-08 (round 1 ACCEPT); waits on M1, M2, A6 | |
| AF2 | attitudes | M3a: a role turn as one awaited call through C5-async: `run-role` and `complete-role` fold into one call that returns the attitude id or a typed failure, the claim held across the wait (redoing the known limit R5.1); offers C1-roles; its recorded-demo cassettes follow the one-call shape; C1's other calls, `relay-role` and the voice format unchanged in meaning | owns "a capability layer: other mods state attitudes as a person or as an agent"; consumes "agentic-harness: roles as agent profiles" | M2 | no | agreed 2026-12-08 (round 1 NARROW, settled round 2); waits on M2 | |
| AF2 | rating | M3b: agent raters on attitudes' one-call role turn; the version bump; C2 unchanged in meaning | owns "absolute ratings of subjects on dimensions, by people and agents" | M3a | no | agreed 2026-12-08 (round 1 ACCEPT); waits on M3a | |
| AF2 | ranking | M3d: comparer agents on attitudes' one-call role turn; the page makes one call; the version bump; its interface unchanged in meaning (the role call's shape is listed as an interface change in its slice) | owns "an order over subjects from pairwise preferences and scores, by people and agents" | M3a | no | agreed 2026-12-08 (round 2 ACCEPT); waits on M3a | |
| AF2 | context-editor | M3c: each utterance's turn as one awaited call through C5-async; the once-a-second settle polling goes; the page still shows a running turn and why one failed, in the person's words | owns "a person changes their context by speaking; what they say becomes the smallest set of edits, removals and creates that matches it" | M2 | no | agreed 2026-12-08 (round 1 ACCEPT); waits on M2 | |
| AF5 | vault | V-R: the version bump to 0.2.0, if collective-stack's P23 was released on 0.1.0 | owns "the participant's secrets as a mod" | A4, A5 | no | agreed 2026-12-08 (not consulted: incubating, no deputy lane; vault imports no host stream); waits on A4, A5 | |
| AF5 | watane | R: the release that accepts only `watane:host@0.2.0`; every mod re-released on it; the integrated demo unpinned | owns "one host, a desktop app around it, and maker tools" | every part above | no | agreed 2026-12-08 | |

## Demands

| id | from part | to project | what the consumer needs, for which story | contract |
|---|---|---|---|---|
| D-AF1 | M2 agentic-harness | watane | AF1: start a Claude session and follow its events live into the console page, answer its asks, run its tools, send the ChatGPT plan's HTTPS request with the host keeping the token; an awaited export that keeps serving the same mod's other calls (answers, Stop) for minutes; dropping a caller's call cancels the turn; dev fakes and contract tests for async functions | C-host2 |
| D-AF2 | M3a attitudes, M3c context-editor | agentic-harness | AF2: run one role or agent turn on the participant's own plan with a prompt the mod composes, and get its answer or a typed failure as the result of one awaited call; a scripted mock that passes the kernel's conformance | C5-async |
| D-AF2r | M3b rating, M3d ranking | attitudes | AF2: an agent's role turn as one awaited call that returns the attitude it stated or a typed failure; a scripted path for tests and the demo | C1-roles |
| D-AF3a | M4 deliberation | system-one | AF3: ask the judge about a claim and its basis and get the result as the answer of one awaited call, no start, poll or timer on the caller's side; the same ask again after a restart or a lost answer gets the same result without spending budget; a call grant shown at install and withdrawable; a scripted fake and contract tests the real judge passes | C8-async |
| D-AF3b | M4 deliberation | agentic-harness | AF3: as D-AF2, for the proposer and other roles | C5-async |
| D-AF3c | M4 deliberation | watane | AF3: a round of steps that resumes after a restart from its last finished step, each finished step not run again; on reopen, the page learns how the round ended without polling; started from the mod's own page call | C-wf |
| D-AF3d | M1 system-one, M4 deliberation | watane | AF3: the judge account's HTTPS request with the host keeping the key; an async export another mod calls under a call grant; the scripted judge answering an awaited call; the mod's writes and step results committed together | C-host2 |
| D-AF4 | M5 blog-based | watane | AF4: read a public file over HTTPS from a host the mod's grant names, the answer awaited in the call, the body readable in parts and stoppable at the mod's own cap; a fake with a body in parts and a failed read | C-host2 |
| D-AF5 | R watane | every mod | AF5: each mod moved to 0.2.0 before the release | C-host2 |

## Contracts

| id | provider | consumer | text | contract tests | status |
|---|---|---|---|---|---|
| C-host2 | watane | every mod | `watane:host@0.2.0`, S434 section 1.3: host streams, `stream-sink`, `stream-producer` and `https-stream` removed; `wasi:http@0.3` to the exact hosts of a mod's grants and account-bound HTTPS for an account the host holds; sessions and toolsets as host resources with today's owner checks; `state.commit`; `timers` kept, `timer-sink.fired` async; collect and subscription functions stay sync. The memory limit only | watane-dev's Harness fakes and contract tests for async functions (A5); A1's record for the concurrency, cancellation and grant-check facts of D-AF1 and D-AF4 | agreed (the human, C1 to C11, watane#528) |
| C-wf | watane (`watane-durable`) | deliberation first; any mod with a durable workflow | `watane:workflow@0.1.0`, S434 section 4.3: start or rejoin a run by workflow name, id and input bytes and await its result; status; cancel; runs scoped by owner and origin | A6's done-when list (S434 section 6) | agreed (the human, C6, C7) |
| C8-async | system-one | deliberation | C8 (collective-stack) as one awaited call: a claim, its basis and a request key the caller chooses and keeps across restarts in; C8's verdict, score in [0, 1] and reasons out, or a typed error; no start, poll or timer for the caller; the same caller and key again returns the recorded result without spending budget; a call grant shown at install, withdrawable. Its form is system-one's to design in M1 | owned by system-one: C8's contract tests and scripted fake, updated before the mod; deliberation builds on them, not on a copy | agreed 2026-12-08 (round 1, both ACCEPT) |
| C5-async | agentic-harness | attitudes, context-editor, deliberation | one role or agent turn on the participant's own plan: a tool-less text prompt the caller composes, in a profile it is allowed; its answer with a session or turn id, or a typed failure that keeps not-allowed, refused, unavailable, failed and unreadable apart, as the result of one awaited call; follow the turn live where a page wants; the kernel's deadline and Stop end a turn; dropping the call cancels it. Open for M2: whether a companion mod still offers a profile through the kernel's `offers` collect. Its form is agentic-harness's to design in M2 | owned by agentic-harness: the C5 conformance suite, run against the kernel and the mock harness | agreed 2026-12-08 (round 1, all ACCEPT) |
| C1-roles | attitudes | rating, ranking | an agent's role turn as one awaited call that returns the attitude id it stated, or a typed failure (refused, unavailable, failed); `run-role` and `complete-role` fold into it; a scripted path for tests and demos; C1's other calls unchanged in meaning | owned by attitudes: C1's conformance suite, extended for the role call | agreed 2026-12-08 (attitudes NARROW, rating ACCEPT round 1, ranking ACCEPT round 2) |

## Decisions

- 2026-12-08, decompose: **the hold** binds every mod part of this initiative. Until its own
  migration part starts, a project builds no new work on host streams, `https-stream`, host durable
  requests, or timers used to poll for an answer. Work in flight may finish; timers for other uses
  stay. Reason: under the clean break the human accepted (C1, watane#528), each such use is rewritten
  in that project's part; this carries watane's own hold (watane PLAN, 2026-12-08) to the mods.
  No consult found work in flight that it stops.
- 2026-12-08, decompose, adopting watane-mods#43 with changes: the stories restated as end-user
  behaviour; the draft's AF3 (a rating run with one awaited call) became AF2 across attitudes,
  rating, ranking and context-editor; parts and contracts state needs, and S434 section 5's sketches
  of the mods' interfaces stay watane's suggestion, for each provider to design; a Demands table
  added; the order follows section 3's rule (the draft put the durable round first), which also fits
  the intent: "async design first", durable workflows "just ... the option".
- 2026-12-08, decompose: **blog-based added** (M5, AF4). S434 section 5 lists every consumer of host
  streams and `https-stream` but misses blog-based, whose follower reads GitHub through
  `https-stream` and exports `stream-sink`. Its consult ACCEPTed.
- 2026-12-08, decompose: **ranking's part grew** from the version bump to M3d, because it calls
  attitudes' `run-role` and `complete-role`, which M3a folds into one call. Ranking ACCEPTed in round
  2. **Rating consumes C1-roles, not C5-async**: its consult found it calls the harness only through
  attitudes' role pattern; its part builds on M3a.
- 2026-12-08, decompose: **triage has no part**: it imports no `watane:host` interface. **gateway** is
  not part of this ledger: collective-stack's ST7b owns it; when traced, its part builds on A4 and is
  built on 0.2.0 only (gateway's vision since gateway#2). **vault**'s bump is part V-R, not consulted:
  incubating, no deputy lane yet, a one-line bump.
- 2026-12-08, decompose: **watane not consulted.** Its parts are S434 section 6's order, the watane
  deputy's own design, reviewed by Codex in five rounds and approved by the human; a consult would
  re-read it. Deputy Scissors keeps watane's PLAN and S433.
- 2026-12-08, decompose, settled in round 1 without the human: system-one's NARROW (the charge-once
  record stays in system-one; the round's durability is in M4 and A6, already agreed);
  agentic-harness's WIDEN (its own turn deadline, step cap and Stop, inside its owns "limits");
  agentic-harness's DECLINE of the round's durability (never assigned to it); attitudes' NARROW
  (the role call changes for rating and ranking, both ACCEPT, so C1-roles); blog-based's NARROW
  (internal deletions only); deliberation's wording point: C8 keeps its word "verdict", and
  deliberation records a judge's answer as an impression, never binding (its never "no binding
  verdicts"), with no contract change.
- 2026-12-08, decompose: charters re-derived before matching: watane (V5: risk appetite, grants first,
  device use outside for now; charter_from f5a07ea2), attitudes (order of work only; bb2c8d2), gateway
  (`wasi:http`; c1fd736).
- 2026-12-08, the human (sync session, on agentic-harness#282): "Let's just remove the lines altogether. It's not that big of a deal. Or maybe substitute it for the positive version: We rely on well-established Rust concurrency primitives, or something along those lines". Both "Never waiting inside a call" lines are removed, not replaced, because the positive form is watane's TC-8 (idiomatic component-model forms first): [agentic-harness#283](https://github.com/civic-tech-pioneer/agentic-harness/pull/283) (3816147) and [system-one#38](https://github.com/civic-tech-pioneer/system-one/pull/38) (b9cb146), the words in each project's design/LOG.md. Charters re-derived: the never line dropped from both. C5-async and C8-async stand as agreed; M1 and M2 wait only on watane A4 and A5.

## Open questions

- Answered 2026-12-08: [agentic-harness#282](https://github.com/civic-tech-pioneer/agentic-harness/issues/282)
  (the "never waiting inside a call" lines). See Decisions; M1 and M2 no longer wait on it.
- **watane** (Deputy Scissors): S434 section 5's consumer list misses blog-based; A2 adds it.
- **agentic-harness** (in M2): whether a companion mod's profile offer (context-editor-profile, through
  the kernel's `offers` collect) stays as it is on 0.2.0; if not, M3c grows by that.

## Routing log

- 2026-12-08 (S434 design session): proposed with watane#523, after Codex approved the design in
  round 5. Not routed: decompose routes once it adopts this file.
- 2026-12-08 (decompose, adoption): INTENT, SPLIT, CONTRACT C-host2, C-wf, C8-async, C5-async,
  C1-roles, DECISION the hold. Round 1 consults: system-one, agentic-harness, deliberation, attitudes,
  rating, context-editor, blog-based; round 2: ranking. Human-gate: agentic-harness#282. Routed:
  watane via Deputy Scissors (A0 ready, A1 to A6 and R agreed, full; blog-based missing from S434
  section 5); the mods via Deputy Rock (each project's part in full, the hold, its contracts:
  agentic-harness, system-one, deliberation, attitudes, rating, ranking, context-editor, blog-based).
  Not routed: triage (no part), vault (V-R waits on A4, A5; no deputy lane; ledger only), gateway
  (ST7b in collective-stack, Decision only), slots and match (parked). Ledger:
  initiatives/async-first.md
- 2026-12-08 (decompose): STATUS routing: Deputy Rock handed the mods' hand-off over to Deputy Paper, which now holds it. Routed: nobody new. Ledger: initiatives/async-first.md
- 2026-12-08 (decompose): ANSWER agentic-harness#282 recorded; charters of agentic-harness and system-one re-derived (never line removed). Routed: Deputy Paper (M1 and M2 no longer wait on #282; one line). Not routed: watane via Deputy Scissors (no change to what it delivers), the other mods (their parts build on M1 or M2 as before). watane-mods#43 still open, superseded by main. Ledger: initiatives/async-first.md
- 2026-12-08 (decompose): STATUS routing: Deputy Paper handed the mods' hand-off, with the #282 update, to Deputy Rock, which now runs the watane factory; later updates go to Rock directly. Routed: nobody new. Ledger: initiatives/async-first.md
- 2026-12-08 (decompose): STATUS A0 in flight inside watane's S433 (watane PLAN on main, copied by Deputy Rock). Routing: Deputy Rock now runs the factory and holds both watane's parts (A0 to A6, R) and the mods' parts; Scissors and Paper are idle. Further hand-offs go to Rock. Routed: nobody new. Ledger: initiatives/async-first.md
