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
| 1 | AF1: Alice watches an agent session live in the console and answers its ask | the console in the kernel's page on a real install | agentic-harness M2's answered ask, on watane S460 (watane#626) | A0 to A5 done; M2 built (S424, S425) except the owner-present answered ask, which waits on watane S460 and agentic-harness#294 |
| 2 | AF3: Bo opens a question in deliberation, closes the page and quits watane mid-round; when he opens watane again the round goes on from its last finished step, and the judge's answer arrives without any polling | deliberation's page on a real install, the app quit and reopened between steps (ST6's demo) | watane A7 (demand 3), attitudes M3a (3), watane S464 (A6's page-start gap), deliberation M4 | M1, A6 done; M4 built on a draft branch (deliberation#151), parked on A7 and M3a since 2026-12-12 |
| 3 | AF2: Alice runs agent roles in her apps: rating's agent raters and ranking's comparer agents finish their work, and a context-editor utterance lands its changes; each turn's answer arrives without the app reading in a loop | rating's and ranking's showcase one-click demos, context-editor's page | watane A7 (3), attitudes M3a (3), rating M3b, ranking M3d, context-editor M3c | M3c ready 2026-12-12 (on M2's realized C5-async); M3a waits on A7 |
| 4 | AF5: Alice updates to the watane release that drops `watane:host@0.1.0`, and every mod of the collection still works | `demo/up.py --check` green on the new release | watane R, every mod's part, triage T last | waits on every part |
| done | AF4: Alice follows another writer and sees which of her posts have fallen behind their sources | blog-based's page on a real install | blog-based M5 | M5 done 2026-12-12 (blog-based S335, #67, 8ff13021): following through awaited reads on 0.2.0. Seeing which posts fell behind their sources is blog-based's FUNCTIONAL Later (BB-SOURCES), outside this initiative |

Rank (section 3), re-ranked 2026-12-12: AF4 is done. AF1's first unbuilt feature is M2's answered
ask (on watane S460), already in flight, so AF1 stays first. AF3's and AF2's first unbuilt feature is
now watane A7 (demand 3: AF2, AF3, AF5); on the tie, AF3 has the shorter chain (A7, M3a, S464, M4)
against AF2 (A7, M3a, M3b, M3d; M3c needs no A7). M3c touches no part in flight and starts now beside
AF1. AF5 last; triage T is the last mod part, since it calls all four providers.

## Parts

| story | project | part | charter line cited | builds on | fake | status | slices |
|---|---|---|---|---|---|---|---|
| all | watane | A0: component-model async refused explicitly at load, with a test ([watane#513](https://github.com/civic-tech-pioneer/watane/issues/513)). S434 section 6 | owns "a narrow substrate: a runtime that connects mods through typed interfaces" | none | no | done (S433) | S433 |
| all | watane | A1: the probe of the wasmtime and guest facts S434 rests on | owns "watane stays a thin layer between the operating system and the mods" | A0 | no | done | |
| all | watane | A2: the spec changes from S434 and A1's facts | owns "watane adds only the general capabilities that mods cannot provide themselves" | A1 | no | done | |
| all | watane | A3: the host core on component-model async (the human's option (a), watane#526). TC-8, F-RUN-3 | owns "a narrow substrate: a runtime that connects mods through typed interfaces" | A2 | no | done (S443); outlet follow-up S452 in flight | S443, S452 |
| AF1 to AF5 | watane | A4: the 0.2.0 agent surface. Delivers D-AF1, D-AF3d, D-AF4 | owns "a person can run a stranger's mod without risk to their data, or to the data and authority of their other mods" | A3 | no | done (S448, S449; ed5538d2) | S448, S449 |
| AF1 to AF5 | watane | A5: watane-dev for 0.2.0 mods | owns "one host, a desktop app around it, and maker tools" | A3 | no | done (S446; 09b99536) | S446 |
| AF3, AF5 | watane | A6: `watane-durable` and `watane:workflow@0.1.0` (C-wf). F-RUN-16. Delivers D-AF3c | owns "watane adds only the general capabilities that mods cannot provide themselves" | A3, A5 | no | done (S450, 655780cf); its page-start gap (D-AF3c "started from the mod's own page call") is watane S464 (watane#667), sketched | S450, S464 |
| AF2, AF3, AF5 | watane | A7 (new 2026-12-12): a 0.2.0 mod that calls other mods can also hear changes through its subscription exports, and is admitted by watane-dev and the host; today pkg's sync-subscription rule (C10) and the async-only rule for a nested-call caller (D006) refuse every such world. Delivers D-AFs | owns "a narrow substrate: a runtime that connects mods through typed interfaces" | A3 | no | done 2026-12-12 (S466, watane#686 f17b1f2a) | S466 |
| AF1, AF2, AF3 | agentic-harness | M2: the kernel, its providers and the console on 0.2.0; offers C5-async; the mock harness passes C5-async's conformance | owns "the kernel mods:agent with its console"; "the capabilities other mods rely on: sessions, asks, consent, limits, resume, both backends" | A4, A5 | no | built (S424, S425 2549200d) except the owner-present answered ask (fail-closed until watane S460, then agentic-harness#294). C5-async realized | S424, S425 |
| AF4 | blog-based | M5: the follower's reads through the standard HTTP client | owns "write posts, keep their versions, publish them, follow other writers, and see what has fallen behind its sources" | A4, A5 | no | done (S335, 8ff13021) | S335 |
| AF3 | system-one | M1: the judge on 0.2.0 answering D-AF3a as one awaited call | owns "decision-making models as a capability ... and the typed interfaces other mods call under a grant"; "the contract tests and a scripted fake" | A4, A5 | no | done (S355, 1d467107) | S355 |
| AF3, AF5 | deliberation | M4: a question round's judge and role steps as a durable workflow on 0.2.0: after the app quits mid-round, the round resumes from its last finished step, finished steps not run again, and the page learns on reopen how the round ended; judge through C8-async and roles through C5-async, never polled; timers only for exploration with the page closed; a resumed role step's draft stays a draft until the person confirms it; its C1 calls through C1-async; its own interface offered as C4-async (every callable function async, unchanged in meaning) for triage and its page. Done when ST6's demo passes with the page closed and the app quit between steps | owns "argument maps on any subject ... proposer, triage, extractor and facilitator roles; judges as a role"; provides "deliberation: one interface for pages, mods and agents" | M1, M2, A6 with S464, A7, M3a | no | agreed 2026-12-08, widened 2026-12-12 (round 1 ACCEPT); built on a draft branch (S463, deliberation#151), parked; done 2026-12-14 (S463, deliberation#157) | S463 |
| AF2, AF3, AF5 | attitudes | M3a: attitudes on 0.2.0. A role turn as one awaited call through C5-async: `run-role` and `complete-role` fold into one call that returns the attitude id or a typed failure, the claim held across the wait and released on any failure (redoing the known limit R5.1); its recorded-demo cassettes follow the one-call shape; every function of its interface another mod calls (C1-async) and its own other callable interfaces async, unchanged in meaning, errors, grants and the source guarantee; a scripted path for tests and demos | owns "a capability layer: other mods state attitudes as a person or as an agent"; consumes "agentic-harness: roles as agent profiles" | M2, A7 | no | agreed 2026-12-08, widened 2026-12-12 (round 1 ACCEPT, NARROW on wording settled); done 2026-12-13 (S493, attitudes#133) | S493 |
| AF2, AF5 | rating | M3b: agent raters on attitudes' one-call role turn; its C1 calls through C1-async; its own interface offered as C2-async (every callable function async, unchanged in meaning); the version bump; scores unchanged to the last digit | owns "absolute ratings of subjects on dimensions, by people and agents" | M3a | no | agreed 2026-12-08, widened 2026-12-12 (round 1 ACCEPT); done 2026-12-13 (S498, rating#100) | S498 |
| AF2, AF5 | ranking | M3d: comparer agents on attitudes' one-call role turn; the page makes one call; its C1 calls through C1-async; its own interface offered as Cr-async (every callable function async, unchanged in meaning); the version bump | owns "an order over subjects from pairwise preferences and scores, by people and agents" | M3a | no | agreed 2026-12-08, widened 2026-12-12 (round 1 ACCEPT); done 2026-12-13 (S499, ranking#115) | S499 |
| AF2, AF5 | context-editor | M3c: each utterance's turn as one awaited call through C5-async; the once-a-second settle polling goes; the page still shows a running turn and why one failed, in the person's words; its own callable functions async; its companion profile mod moved to 0.2.0 in time for R | owns "a person changes their context by speaking; what they say becomes the smallest set of edits, removals and creates that matches it" | M2 | no | agreed 2026-12-08, widened 2026-12-12 (round 1 ACCEPT); ready 2026-12-12 (C5-async realized by S424, S425); done (S465) | S465 |
| AF5 | triage | T (new 2026-12-12): triage on 0.2.0: its calls to attitudes, rating, ranking and deliberation through C1-async, C2-async, Cr-async and C4-async; its own callable functions async; behaviour unchanged; its agent rater and comparer turns each one awaited `role-turn` call to rating and ranking (C2-async, Cr-async), the comparer naming the pair it took from `next-pairs`, in place of the split `run-role`/`complete-role` calls (changed 2026-12-13); how its own page exports drive those turns is triage's to design | owns "a board of work items from a source, rated, ranked, and its top tested by deliberation"; "where rating, ranking and deliberation meet" | M3a, M3b, M3d, M4, M3a2, M3d2 | no | agreed 2026-12-12 (round 1 ACCEPT, NARROW settled); M3a, M3b, M3d, M4 done; waits on M3a2 and M3d2 (D-AF5c) | |
| AF5 | agentic-harness | M2b (new 2026-12-14, D-AF5c): a role turn refused because the owner's live-session cap is reached is told apart from every other `unavailable` by a stable code the contract names (not by message text), and only that cause carries it; the C5 conformance suite pins it. Delivers D-AF5k | owns "the capabilities other mods rely on: sessions, asks, consent, limits, resume, both backends" | M2 | no | agreed 2026-12-14 (round 1 NARROW to a code, settled: attitudes' NEED allows a code); ready | |
| AF5 | attitudes | M3a2 (new 2026-12-14, D-AF5c): a role turn that cannot start because the role's claim on that item is held by a turn in flight, and one refused by the participant's live-session cap, each fail as its own typed case of the role failure, apart from every other refusal, unavailability or failure; a held claim is reported without taking a second claim; C1's conformance suite covers both; consumers that do not call the role turn keep working | owns "a capability layer: other mods state attitudes as a person or as an agent ..." | M3a, M2b | no | done 2026-12-15 (attitudes S533, PR #172; the two cases through `role-turn-detailed`, see history) | |
| AF5 | ranking | M3d2 (new 2026-12-14, D-AF5c): ranking's role-turn failure carries attitudes' two new cases through unchanged, under the same names | owns "an order over subjects from pairwise preferences and scores, by people and agents"; consumes "attitudes" | M3a2 | no | agreed 2026-12-14 (round 1 ACCEPT, WIDEN of Cr-async's failure set) ; waits on M3a2 | |
| AF5 | vault | V-R: the version bump to 0.2.0, if collective-stack's P23 was released on 0.1.0 | owns "the participant's secrets as a mod" | A4, A5 | no | agreed 2026-12-08 (not consulted); done (S469, vault#17, 9c2db986) | |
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
| D-AF3e | M4 deliberation | attitudes | AF3: the C1 functions the round calls (reads and writes of subjects, attitudes, drafts, declarations, replay, the judge's relay) reachable from a 0.2.0 mod, unchanged in meaning | C1-async |
| D-AF5t | T triage | attitudes, rating, ranking, deliberation | AF5: each provider's interface reachable from a 0.2.0 triage, unchanged in meaning, with a scripted path for triage's tests | C1-async, C2-async, Cr-async, C4-async |
| D-AFs | M3a attitudes, M3b rating, M3d ranking, M4 deliberation, T triage | watane | AF2, AF3, AF5: a 0.2.0 mod that calls other mods still hears their changes (and its own) through its subscription exports, admitted by watane-dev's check and the host | C-host2 |
| D-AF5c | T triage (through M3b rating, M3d ranking) | attitudes | AF5: when an agent's role turn cannot start because the role's claim on that item is already held by a turn in flight, or because the participant's live-session cap is reached, the caller can tell those two apart from every other refusal, unavailability or failure, so triage can pace its batches and say which board is blocked | C1-async (changed 2026-12-14), Cr-async (changed 2026-12-14) |
| D-AF5k | M3a2 attitudes | agentic-harness | AF5: tell a role turn refused because the participant's live-session cap is reached apart from every other unavailability, by type or by a stable code the contract names, not by message text | C5-async (changed 2026-12-14) |
## Contracts

| id | provider | consumer | text | contract tests | status |
|---|---|---|---|---|---|
| C-host2 | watane | every mod | `watane:host@0.2.0`, S434 section 1.3: host streams, `stream-sink`, `stream-producer` and `https-stream` removed; `wasi:http@0.3` to the exact hosts of a mod's grants and account-bound HTTPS for an account the host holds; sessions and toolsets as host resources with today's owner checks; `state.commit`; `timers` kept, `timer-sink.fired` async; collect and subscription functions carry no future, stream or resource; since A7 (S466) they may be async in 0.2.0, each subscription function matching its outlet function, async ABI included, and an outlet may add functions in a compatible version. The memory limit only | watane-dev's Harness fakes and contract tests for async functions (A5); A1's record for the concurrency, cancellation and grant-check facts of D-AF1 and D-AF4 | agreed (the human, C1 to C11, watane#528); changed 2026-12-12 (A7, S466: subscription and collect functions no longer bound to sync) |
| C-wf | watane (`watane-durable`) | deliberation first; any mod with a durable workflow | `watane:workflow@0.1.0`, S434 section 4.3: start or rejoin a run by workflow name, id and input bytes and await its result; status; cancel; runs scoped by owner and origin | A6's done-when list (S434 section 6) | agreed (the human, C6, C7) |
| C8-async | system-one | deliberation | C8 (collective-stack) as one awaited call: a claim, its basis and a request key the caller chooses and keeps across restarts in; C8's verdict, score in [0, 1] and reasons out, or a typed error; no start, poll or timer for the caller; the same caller and key again returns the recorded result without spending budget; a call grant shown at install, withdrawable. Its form is system-one's to design in M1 | owned by system-one: C8's contract tests and scripted fake, updated before the mod; deliberation builds on them, not on a copy | agreed 2026-12-08 (round 1, both ACCEPT) |
| C5-async | agentic-harness | attitudes, context-editor, deliberation | one role or agent turn on the participant's own plan: a tool-less text prompt the caller composes, in a profile it is allowed; its answer with a session or turn id, or a typed failure that keeps not-allowed, refused, unavailable, failed and unreadable apart, as the result of one awaited call; follow the turn live where a page wants; the kernel's deadline and Stop end a turn; dropping the call cancels it. Open for M2: whether a companion mod still offers a profile through the kernel's `offers` collect. Its form is agentic-harness's to design in M2 | owned by agentic-harness: the C5 conformance suite, run against the kernel and the mock harness | agreed 2026-12-08 (round 1, all ACCEPT) |
| C1-async | attitudes | rating, ranking, deliberation, triage | `mods:attitudes/api` on 0.2.0: every function async, unchanged in meaning, errors, grants and the source guarantee; an agent's role turn as one awaited call that returns the attitude id it stated, or a typed failure (refused, unavailable, failed), `run-role` and `complete-role` folded into it; a scripted path for tests and demos (its form is attitudes' to design in M3a). Replaces C1-roles (2026-12-08), which kept C1's other calls sync | owned by attitudes: C1's conformance suite, extended for the role call and moved to async | agreed 2026-12-12 (attitudes, rating, ranking, deliberation, triage ACCEPT, round 1) |
| C2-async | rating | triage | `mods:rating/api` on 0.2.0, every callable function async, unchanged in meaning; a scripted path for triage's tests; an agent rater's turn as one awaited call `role-turn(scale, name, subject, dimension)` that returns the attitude id, or attitudes' typed role failure (C1-async's `role-failure`) passed through unchanged, so a case or payload attitudes adds later reaches the caller without a rating change; `run-role` and `complete-role` folded into it; only the role's creator may call it; a shared space refuses it as `run-role` did (`refused`); dropping the call cancels the turn and releases its claim, with no rejoin. `run-demo` stays stepwise | owned by rating: its contract tests, moved to async | changed 2026-12-13 (S498 BLOCKED: role-turn folds run-role/complete-role; rating, ranking, triage round 1 and 2) |
| Cr-async | ranking | triage | `mods:ranking/api` on 0.2.0, every callable function async, unchanged in meaning; triage's tests use attitudes' C1-async scripted path through ranking's interface; a comparer agent's turn as one awaited call `role-turn` taking `run-role`'s arguments and an optional pair the caller already took from `next-pairs` (given: ranking checks it belongs to the ranking and the role to the frame, and takes no other pair; none: ranking picks one as `run-role` did), returning what `complete-role` returned, or a failure declared in ranking's WIT: attitudes' `role-failure` cases passed through unchanged plus ranking's own refusals before attitudes is called (`role_not_in_frame`, `no_pair`); `run-role` and `complete-role` folded into it; dropping the call cancels the turn and releases its claim, with no rejoin | owned by ranking: its contract tests, moved to async | changed 2026-12-13 (as C2-async; optional pair asked by triage, accepted by ranking round 2) |
| C4-async | deliberation | triage | `mods:deliberation/api` on 0.2.0, every callable function async, unchanged in meaning; its changes still published; a scripted path for triage's tests | owned by deliberation: its C4 contract tests, moved to async | agreed 2026-12-12 (both ACCEPT, round 1) |
| C5-async change (2026-12-14) | agentic-harness | attitudes | in addition to C5-async: a turn refused because the owner's live-session cap is reached is `unavailable` with the stable code `session-limit` leading its payload, emitted for that cause only; other causes keep their codes; callers read the leading code only, the prose after it stays free; a typed case waits for a later `mods:agent` version | owned by agentic-harness: the C5 conformance suite pins the code | agreed 2026-12-14 (round 1) |
| C1-async change (2026-12-14) | attitudes | rating, ranking, deliberation, triage | in addition to C1-async: a new role-turn form beside `role-turn` (amended 2026-12-15, S533 r1: `role-turn` and its 3-case `role-failure` stay unchanged so compiled consumers still link) returns a role failure with two more cases, `claim-held` (the role's claim on that item is held by a turn in flight; no second claim taken) and `session-limit` (the participant's live-session cap, from C5's `session-limit` code); every other refusal, unavailability or failure stays as it is; rating passes them through by type (C2-async), ranking under the same names (Cr-async) | owned by attitudes: C1's conformance suite, one test per case | agreed 2026-12-14 (round 1) |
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
- 2026-12-12, decompose (run by Deputy Scissors, reopened on deliberation#151's second BLOCKED, comment 7645603778): **0.2.0's nested-call rule reaches every caller.** watane D006 (2026-12-09, after this split was agreed) admits a mod's call to another mod only as an async import to an async export, and a calling mod may expose only async functions. So every provider another 0.2.0 mod calls, and every calling mod's own interface, goes async. C1-roles kept C1's other calls sync and triage had no part: both reopened. M3a, M3b, M3d, M3c and M4 widen to async interfaces (C1-async, C2-async, Cr-async, C4-async); triage gains T for AF5 (it calls four providers; "imports no watane:host interface" was the wrong test); M4 builds on M3a. Six round-1 consults, all ACCEPT; no round 2: no narrowing moved work to another project.
- 2026-12-12, decompose: **watane A7, the root cause.** pkg TECHNICAL's C10 makes a subscription function sync, and D006 refuses any sync export in a world with a nested call, with no exemption for subscriptions (`pkg/src/world.rs`: the async-only loop runs over every exported interface). So attitudes, rating, ranking, deliberation and triage, each a caller with a `changes` subscription export, cannot be admitted on 0.2.0 at all, whatever they do. Four consults assumed subscriptions were exempt. A7 lands in watane's owns "a runtime that connects mods through typed interfaces"; how (async subscriptions, or sync ones barred from nested calls) is watane's design. M3a and M4 build on it; M3c does not (context-editor exports no subscription).
- 2026-12-12, decompose, settled in round 1 without the human: attitudes' NARROW (C1 has no lens or worklist function; those are each capability's aggregate, so the wording drops, no work moves); triage's NARROW (triage imports no judge; C8-async stays deliberation's, my brief's error); deliberation's NARROW of the AF3 demo (the page-start path is watane S464, already A6's agreed gap); triage's DECLINE of a shim to 0.1.0 providers (never asked; the rule forbids it).

- 2026-12-12, decompose (run by Deputy Paper): **C-host2 text after A7.** A7 merged (watane S466, #686 f17b1f2a): pkg and host admit async subscription and collect functions in 0.2.0, matched to the outlet function by type and async ABI; an outlet may grow in a compatible version (watane pkg 5.2, host 9.2). C-host2's "collect and subscription functions stay sync" is replaced to match. The change only widens what a consumer may export, so no consumer's agreed part shrinks. Reason: A7's own ruling (watane#686 F1.2). Decided by the deputy, within A7 as agreed.

- 2026-12-13, decompose (run by Deputy Rock, on rating#101's BLOCKED S498): **the split role calls fold in every capability.** C1-async removed attitudes' `run-role`/`complete-role`; rating's C2 and ranking's Cr exported the same pair, which triage calls. Rating, ranking and triage ACCEPT one awaited `role-turn` in each (option A); the shim keeping a synthetic session handle in rating or ranking state (option B) is DECLINED by both ("no owns line covers it"; ranking: "ranking never starts sessions"), and the human's "not put something custom next to it if we don't need to" stands against it. Round 2: ranking NARROWs to declare its failure type in its own WIT (attitudes' cases plus `role_not_in_frame`, `no_pair`) and ACCEPTs an optional caller-named pair (triage takes pairs from `next-pairs` itself); rating NARROWs the clause naming `already_claimed`/`session_limit`, since attitudes' `role-failure { refused, unavailable, failed }` carries no payload. That remainder becomes demand D-AF5c on attitudes, needed by triage T only; M3b and M3d go on without it. C2-async and Cr-async changed; T's line changed.

- 2026-12-14, decompose (Deputy Rock): D-AF5c settled in round 1 across three layers. Attitudes: two typed cases (ACCEPT). Agentic-harness: NARROW from a new `role-error` case to a stable `session-limit` code inside `unavailable`, because a new variant case would break the compiled consumers context-editor and deliberation (both done); attitudes' NEED allowed either form, so the narrowing stands without the human. Ranking: ACCEPT passing the cases through (WIDEN of its failure set). Rating needs no part: C2-async already promises a case attitudes adds reaches the caller without a rating change. T now builds on M3a2 and M3d2. Ledger statuses brought up to date: M3a, M3b, M3c, M3d, M4 done.
- 2026-12-15, Deputy Scissors (S533 review r1 F1.1): a new variant case in `role-failure` inside `mods:attitudes@0.2.0` makes compiled rating and ranking fail to link (the host checks each used import's type). Ruled the compatible form, as agentic-harness did for C5: `role-turn` and `role-failure` unchanged; the two cases come through a new function beside it; ranking M3d2 calls that function. OPEN for the next decompose run: D-AF5c names triage reaching the cases through M3b rating, but C2-async's pass-through promise does not hold for a type change and rating has no part: give rating a part (call the new function) or narrow T to ranking's and attitudes' paths.
## Open questions
- T (2026-12-13, triage's round 1): today triage's page keeps pending raters and pairs per board and resumes them after a reload by completing them later; an awaited `role-turn` is cancelled when its call drops, with no rejoin, so that resume goes. Owner: triage's deputy at T's sketch; to the human if it narrows what a person can do (triage FUNCTIONAL).

- Answered 2026-12-08: [agentic-harness#282](https://github.com/civic-tech-pioneer/agentic-harness/issues/282)
  (the "never waiting inside a call" lines). See Decisions; M1 and M2 no longer wait on it.
- **watane** (Deputy Scissors): S434 section 5's consumer list misses blog-based; A2 adds it.
- **agentic-harness** (in M2): whether a companion mod's profile offer (context-editor-profile, through
  the kernel's `offers` collect) stays as it is on 0.2.0; if not, M3c grows by that.
- **watane** (Deputy, in A7's design): which form lets a calling 0.2.0 mod keep subscriptions; and (ranking's question) whether the MCP toolset awaits async exports, so an agent reaches an async interface by the same tool names.
- **agentic-harness** (context-editor's question): until R, does the 0.2.0 kernel still collect `mods:agent/offers@0.1.0` from a 0.1.0 companion mod (context-editor-profile)? If not, M3c moves the profile mod in the same slice.
- **attitudes** (in M3a): the scripted path for tests and demos: today's `replay`, async and unchanged in meaning, or a new typed entry. Attitudes' design; C1-async only needs that one exists.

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
- 2026-12-12 (decompose, run by Deputy Scissors): STATUS A0 to A6, M1, M5 done, M2 built but for the answered ask, AF4 done; reopened on deliberation#151 (C1 sync under D006). Round 1 consults: attitudes, deliberation, rating, ranking, triage, context-editor (all ACCEPT; three NARROWs settled). SCOPE M3a, M3b, M3d, M3c, M4 widened; new parts watane A7, triage T; CONTRACT C1-async (replaces C1-roles), C2-async, Cr-async, C4-async. Routed: watane (A7 ready, full; the deputy that holds it ran this turn); deliberation (M4 builds on A7, M3a; C4-async); attitudes (M3a widened, C1-async; waits on A7); rating, ranking (C1-async, own async interface); context-editor (M3c ready, full); triage (T, its contracts). All through Deputy Scissors, which runs every project's deputy lane now. Not routed: system-one, blog-based, agentic-harness (no change to what they deliver; agentic-harness gets one open question in the ledger), vault (unchanged). Ledger: initiatives/async-first.md
- 2026-12-12 (decompose, run by Deputy Paper): STATUS A7 done (S466). CONTRACT C-host2 changed (subscription/collect may be async, matched to the outlet). Routed: ledger only; the consumers (attitudes, rating, ranking, deliberation, triage) are planned by the same deputy, who updates their PLAN copies of C-host2 when it next writes them. Not routed: context-editor, system-one, agentic-harness, blog-based (no subscription export; text change does not alter what they deliver). Ledger: initiatives/async-first.md
- 2026-12-13 Deputy Rock (decompose): CONTRACT C2-async change -> rating, triage (full, identical); CONTRACT Cr-async change -> ranking, triage (full, identical); SCOPE T -> triage (ledger); DEMAND D-AF5c proposed -> attitudes (not routed yet: consult before T). Answers: S498 brief (rating); S499 on its turn's end (ranking). Not routed: deliberation, context-editor, agentic-harness, watane, system-one (no change to their parts or contracts).
- 2026-12-14 Deputy Rock (decompose): CONTRACT C5-async change -> agentic-harness, attitudes (full, identical); CONTRACT C1-async change -> attitudes, ranking (full, identical; ranking passes the cases on); SCOPE M2b -> agentic-harness, M3a2 -> attitudes, M3d2 -> ranking; STATUS M3a M3b M3c M3d M4 done (ledger). Routed by: this deputy copies M2b into agentic-harness PLAN.md now (ready). Not routed: rating (C2-async already passes new cases through by type), deliberation and context-editor (C5 code breaks no consumer; C1 consumers that do not call role-turn keep working, M3a2 promises it), watane, triage (T's line updated in the ledger, waits). Ledger: initiatives/async-first.md
