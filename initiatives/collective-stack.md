# collective-stack: the explicit collective-intelligence stack

Ledger of the decompose skill (sole writer). Projects: attitudes, rating, ranking, deliberation,
triage, agentic-harness, watane. Opened 2026-12-01 by the human's sync session ("Yes, decompose
here"), after no deputy found the five projects adopted 2026-11-30.

## Intent

2026-11-30 17:47 UTC, the human: "I think I want this to work slightly differently. I effectively
want a capability layer which consists of back-end that is reusable across Watane mods or apps. Of
course, we can include a UI with it as well. But the idea would be that we offer, for example,
collaborative or agentic ranking or rating as a tool, and we offer deliberation as a tool, which is
in all cases, it can be collaborative or agentic. And then we have a UI of course to expose object
made or to make it easy for humans to start new deliberation, rating, or ranking object. But it
shouldn't be exclusively individual objects. The idea would be that these are capabilities that we
can reuse across different kinds of collaborative apps. For example, we might build a Triage app.
And this might reuse both those capabilities to help identify an initial rating or ranking for work
items, and maybe it puts the top three work items also in a deliberation to really know for sure
that we are going to work on the most important items. That's just one idea among many possible
ones.

The more general idea to take away is that we have these kind of multi-agent capabilities, where
both agents and humans join forces to provide their individual perspectives on something, and then
we build aggregates over those subjective stances / propositional attitudes. So, in essence, I want
a raw capability layer for this incremental data flow graph that allows us to build this and then
build a capability layer for various kinds of recurring things on top, such as rating, ranking, and
deliberation; Those we can then in turn use in various social applications that we might want to
build."

2026-11-30 18:20 UTC, the human: "I should add that despite this being a capability layer, that
doesn't mean it's only going to be WIT/MCP with some rust WASI implementation. Like Computenet
demo's, I do want some slick UI for it as well to showcase the capabilities in isolation."

## Stories

| rank | story | demo | demand it builds | status |
|---|---|---|---|---|
| 1 | ST1: Alice rates her backlog with two agent raters and sees where they split | rating showcase page: one-click demo, lens switch people/agents/both, split and divergence marked, worklist | attitudes core (D1, demand 4), rating (3), watane interface test (D11) | agreed |
| 2 | ST2: Fay orders items by comparing pairs; two comparer agents make the top five sure | ranking showcase page: one-click demo, own and pooled order, top-k sure/likely, next-pairs worklist | ranking (3), refs naming two subjects (D2) | agreed; runs beside ST1 once P1 is done |
| 3 | ST3: Alice triages factory/PLAN.md: agents rate and compare 30 items within minutes, she fixes splits and close pairs, gets one order | triage page | ranking stated priors (D3), triage (2) | agreed |
| 4 | ST4: Alice tests her top three in deliberation; a crux she answers moves an item out of the top | deliberation live map and the triage page; real Jev only as a deputy probe on the Mac | deliberation (1), rating judges per dimension (D7), Jev key for a non-Claude mod (C7) | agreed; starts after ST3's demo |
| 5 | ST5: a team triages one shared space | not traced | watane V7 asks W1 to W4 (attitudes TECHNICAL 8) | parked: see Open questions |

## Parts

| story | project | part | charter line cited | builds on | fake | status | slices |
|---|---|---|---|---|---|---|---|
| ST1, ST2 | attitudes | P1: the L1 store (subjects with ordered refs, state/draft/retract, current, provenance, voices, mute), the attitudes-agg crate (Aggregate contract, recompute engine, DAG with cycle refusal), lenses, worklists and claims, the role pattern (worklist + writable kinds + voice or draft over a harness profile), replay of a capability's recorded cassette into demo spaces only (provenance "recorded", no agent session), attitudes.wit (C1), the shared SolidJS UI kit, the drafts/confirm page. One home only. Only as far as ST1 and ST2 need. | owns "every perspective is one attitude: author, subject, kind, value, provenance"; "the aggregate contract: an aggregate is a deterministic function of the attitudes it reads; worklists and lenses" | none | no | agreed, ready | |
| ST1 | watane | P10: a contract test provider event -> importer subscription -> importer's own event -> importer page, on two fixture mods; a note in host TECHNICAL 16 (Provides) naming the re-emit pattern. No host code. | owns "a runtime that connects mods through typed interfaces" | none | no | agreed, ready | |
| ST1 | rating | P2: stage 2 steps 1 and 2: scales, dimensions, ratings on [1,9], score, split, creator's override, Eisenhower preset, rater role, people-vs-agents divergence, bias-safe worklist, judges per dimension, own entries, the page (list, inspect, govern, rate) with its demo seed and cassette | owns "absolute ratings of subjects on dimensions, by people and agents; aggregate, split, score, quadrants" | P1 | no | agreed | |
| ST2 | ranking | P3: steps 1 and 2 and top-k: rankings, pairwise preferences, Bradley-Terry per author and pooled, split, comparer role, next-pairs worklist, top-k with confidence without a prior, own entries, the page (list, inspect, govern, compare) with its demo seed and cassette (no prior until P4) | owns "an order over subjects from pairwise preferences and scores, by people and agents" | P1 | no | agreed | |
| ST3 | ranking | P4: step 3: tiers and stated priors (`ranking.prior`, per mille with a label, from the creator's voices), fusion, top-k with the prior | owns "an order over subjects from pairwise preferences and scores" | P2, P3 | no | agreed | |
| ST3 | triage | P5: steps 1 and 2: items from a markdown file the person picks (file input on the page, text to its logic by watane.call, no grant; at most 1 MiB per call), item subjects keyed by a source hash, a rating scale (Eisenhower preset) and a ranking opened over them, quadrants, the score-to-prior bridge (triage TECHNICAL 2: rating's scores stated as `ranking.prior` in voice `agent:triage/bridge`), one order, the merged worklist, the triage page from the UI kit, copy-to-clipboard. Never writes back to the source. | owns "a board of work items from a source, rated, ranked, and its top tested by deliberation" | P2, P3, P4 | no | agreed | |
| ST4 | watane | P11: the app offers the key section to a mod that holds an `Http` grant and declares a judge (a pkg manifest mark, app 16 Q13), not only to Claude Code providers; spec-change in app 19.4, app 16 Q13 and pkg; S63 variant with a non-Claude mod. Host unchanged (19.4 keys the account by the caller's identity). | owns "a person can run a stranger's mod without risk to their data ... each authority is explicit, minimal and visible" | none | no | agreed; starts after ST3's demo | |
| ST4 | deliberation | P6: step 1 plus cruxes (VoI top three, sway) in the worklist: open on a subject (idempotent), claims, edges as claims, stances, one proposer, Jev's impressions as agent-voice attitudes "judge (Jev) for Alice", DF-QuAD, three lenses, the answer as an aggregate (per mille), the live-map page (list, inspect, govern, raise and stance) with its seed and cassette. Jev through watane host 19.4's `judge` account: published mod, Jev's origin in `[http]`, exports `stream-sink` and `timer-sink`, key and origin entered by the person on its manager page; timers drive only one proposer round, impressions and cruxes. Cloud teams and previews use the scripted judge (host 19.9). Best-first exploration, budget, stop rule stay in step 2. | owns "argument maps on any subject: claims, edges that are claims, stances; credence, value of information, cruxes" | P1, P11 | no | agreed; starts after ST3's demo | |
| ST4 | rating | P7: nothing new: judges per dimension come with P2 (rating F-AGT-2) | owns "absolute ratings of subjects on dimensions, by people and agents" | P2 | no | done with P2 | |
| ST4 | triage | P8: each item entering the top opens a deliberation; the answer-to-rating bridge (triage TECHNICAL 2: the answer rated on "holds up" by `agent:triage/bridge`, named judge of that dimension); the order stays advice | owns "a board of work items from a source, rated, ranked, and its top tested by deliberation" | P5, P6, P7 | no | agreed; starts after ST3's demo | |
| ST1 to ST4 | agentic-harness | P9: nothing new; role sessions use `mods:agent@0.1.0` `sessions` as built (C5) | owns "the capabilities other mods rely on: sessions, asks, consent, limits, resume, both backends" | none | no | done (existing) | |

## Demands

| id | from part | to project | what the consumer needs, for which story | contract |
|---|---|---|---|---|
| D1 | P2 rating | attitudes | ST1: current, state, draft, lenses, claims; the Aggregate contract and recompute engine; the UI kit | C1 |
| D2 | P3 ranking | attitudes | ST2: as D1, plus subjects whose refs name other subjects (ranking.pair refs [ranking, a, b]) | C1 |
| D3 | P5 triage | ranking | ST3: stated priors (`ranking.prior`) from the creator's voices, fused as tiers are | C3 |
| D4 | P5 triage | rating | ST3: open-scale with the Eisenhower preset, add, scores, split, worklist with priority in [0,1], scores-changed | C2 |
| D5 | P5 triage | ranking | ST3: open-ranking with stated priors, add, order/top with certainty per place, next-pairs with priority in [0,1], order-changed, lenses; idempotent per board (triage keeps the frame stable) | C3 |
| D6 | P8 triage | deliberation | ST4: open (idempotent), answer per mille, cruxes with priority in [0,1], changed | C4 |
| D7 | P8 triage | rating | ST4: a dimension whose judge is the bridge voice; an unrated dimension is left out of the score | C2 |
| D8 | P6 deliberation | attitudes | ST4: subject types and kinds open to any capability (deliberation.* declared by deliberation), an edge as a subject naming its two ends | C1 |
| D9 | P2, P3, P6 | agentic-harness | ST1, ST2, ST4: a tool-less session a mod starts for a role under a profile the participant enabled; a stable role and profile name for the voice label | C5 |
| D10 | P6 deliberation | watane | ST4: Jev's key kept by the host for one origin, the mod never holding it; work while the page is closed | C7 |
| D11 | every capability | watane | ST1+: a mod provides a typed interface other mods import, and an event its importers' pages can follow | C6 |

## Contracts

| id | provider | consumer | text | contract tests | status |
|---|---|---|---|---|---|
| C1 | attitudes | rating, ranking, deliberation, triage | `attitudes.wit` (attitudes TECHNICAL 7): `subject(space, type, title, body, refs) -> id`, `get(id)`; `state(space, subject, kind, value, prov, voice)`, `draft(...)`, `retract(space, subject, kind, voice)`; `current(space, kinds, subjects?) -> list<attitude>`; `drafts(space)`; `confirm(drafts)` shown in the attitudes page, never by the caller; `claim(space, worklist, item, ttl)`, `claims(space)`; event `changed` with no space and no kind (a subscriber re-reads through checked calls). F-SAF-1 (attitudes D001, 2026-12-01): a `declare` call bound to the host caller identity names the kinds a capability reads and writes; the participant approves per space on the attitudes page; access = declared ∩ approved; a kind is owned by the full identity that declared it for writing; attitudes stamps caller and space into origin and prov; a grant covers the immediate caller only. Plus the attitudes-agg Aggregate contract (TECHNICAL 4: pure, deterministic, versioned, lenses as parameters, worklists as aggregates) and the UI kit (TECHNICAL 6). Recorded cassettes replay only into demo spaces, provenance "recorded". | owned by attitudes: a conformance suite for attitudes.wit and an oracle test of any engine against the recompute engine on seeded random logs; consumers run it | agreed |
| C2 | rating | triage | `rating.wit` (rating TECHNICAL 6): `open-scale(space, frame, preset?) -> scale`; `set-dim(scale, dim) -> dim`; `add`, `remove(scale, list<subject>)`; `rate(scale, subject, dim, milli or declined, voice or draft)`; `scores(scale, lens) -> list<row>`; `worklist(scale, lens, taker?)`; event `scores-changed(scale)`; `override(scale, subject, milli?)`, creator only. Judges per dimension (rating F-AGT-2); `rate` takes a basis. The full interface is rating TECHNICAL 6. | owned by rating: scores@1 golden values ported from ComputeNet | agreed |
| C3 | ranking | triage | `ranking.wit` (ranking TECHNICAL 6): `open-ranking(space, frame) -> ranking`; `add`, `remove(ranking, list<subject>)`; `prefer(ranking, a, b, a or b or equal, voice or draft)`; `tier(ranking, subject, tier, voice or draft)`; `order(ranking, lens) -> list<row>`; `top(ranking, lens, k) -> list<row>`; `own(ranking, author)`; `next-pairs(ranking, lens, taker, count)`; event `order-changed(ranking)`; `prior` (stated priors). The full interface is ranking TECHNICAL 6. | owned by ranking: PairwiseFit golden values and order-independence | agreed |
| C4 | deliberation | triage | `deliberation.wit` (deliberation TECHNICAL 5): `open(space, subject, question?, positions) -> question-id`, idempotent; `answer(space, question, lens, semantics?) -> list<root-credence>` (per mille); `cruxes(space, question, lens) -> list<crux>` with VoI and sway; `raise-claim`, `raise-edge`, `stance` in the caller's own agent voice or as the participant's drafts, with `prov` naming the caller; event `changed(space, question)`. The full interface is deliberation TECHNICAL 5. | owned by deliberation: DF-QuAD golden maps; idempotent open | agreed |
| C5 | agentic-harness | rating, ranking, deliberation | A client imports `mods:agent@0.1.0` `sessions` (harness TECHNICAL 2.3): `profiles()`, `check(profile, overlay)`, `start(key, profile, overlay, input)` idempotent by key, returning a session id at once; `attach(session, after, caps)` or `read(session, after, before, max)`; `delete`. Only the participant gives a client a profile (9.10): a capability may offer its role profile (`offers.profiles`, 2.3); the participant adopts (`store`) and allows it for that client (`allow`, an `agent-access.ask` answered in the app); `start` uses the pinned version; `withdraw` ends its turns. Tool-less: `tools: []` on Claude, no toolsets, skills or delegates on OpenAI (11, 9.5); the overlay only narrows (`system-prompt-append` carries the role's prompt). The answer (9.4): a `message` entry with role `agent`, then a `turn` entry ending `idle` or `idle {failed}`; with the profile's `json-schema` the kernel checks the structured answer. No kernel replay of recorded answers. | owned by agentic-harness: stage F's AGT-J7 (case 86); cloud teams test on `watane-dev serve --script` with dev's fake claude, scripted Responses server and fake access answers (watane S172 `094804b8` or later) | agreed |
| C6 | watane | every capability | Mod-to-mod typed interfaces as built (spec TECHNICAL 3, 4; host 4.5, 6.4, 9.1 to 9.3). An event reaches the subscribing mod's export only; its pages get it when that mod re-emits its own event (host 8.5: watane.js "reaches only its own mod"). | owned by watane: P10's two-fixture-mod test | agreed |
| C7 | watane | deliberation | Account `judge` (host 19.4, N10): keyed by the calling mod's identity, one origin, POST only, no redirects, the host adds `Authorization`; local and preview mods get `no-account`; the scripted judge for previews (19.9). Timers are durable and fire into `timer-sink.fired` (19.6); work continues while the app runs with no page open, not while it is quit. From P11: the app offers the key section to a non-Claude mod that declares a judge. | owned by watane: S63 variant with a non-Claude mod (P11) | agreed |

## Decisions

- 2026-12-01, decompose: story order ST1, ST2, ST3, ST4. Read literally, section 3's "the story whose chain builds the most demand not yet built" ranks ST4 first, since its chain contains every layer; that would build all layers at once, against the human's "build each need one by one, end to end" (2026-11-30 20:01). Ranked instead by the highest-demand primitive each story builds first, then the shorter chain: ST1 and ST2 build attitudes (demand 4) in the shortest chains. Also the attitudes vision's order of work. Proposed skill fix: say this in section 3.
- 2026-12-01, decompose: one call round for all layers at once (section 6 runs rounds per layer). Every demand could be read from the projects' own TECHNICAL "needs" tables, so a top-down round per layer would have added three sequential rounds with nothing new to learn. Round 2 went only to the parts that changed: attitudes, deliberation, watane.
- 2026-12-01, decompose: no fakes. The human prefers the real dependency first; ST2 runs beside ST1 once P1 is done, on the real P1.
- 2026-12-01: Jev is reached through watane's `judge` account (C7), not as an agentic-harness role. Deliberation proposed a harness role backend on the Mac; the harness charter covers sessions "on the participant's own subscriptions, Claude and ChatGPT", and watane's host 19.4 already keys the account by the caller. Deliberation accepted in round 2. The real-Jev part of ST4 is a deputy probe on the Mac (Jev's key stays on the Mac, Human answers in watane's factory/PLAN.md); cloud acceptance uses the scripted judge.
- 2026-12-01: recorded demo answers are replayed by attitudes' role pattern (P1) into demo spaces only, labelled recorded. agentic-harness declined a kernel replay ("no owns line covers it"); each capability ships the cassette content (attitudes TECHNICAL 6, "Demo seed").
- 2026-12-01: a capability page follows another mod's event through its own mod's re-emitted event (watane NARROW of D11; attitudes confirmed). Internal to each project from here; attitudes TECHNICAL 6 is reworded when P1 lands.
- 2026-12-01: charter of attitudes, `provides` widened by the shared UI kit and the cassette replay (attitudes VISION A7 "All pages share one visual language, so an app that composes them looks like one app"; TECHNICAL 6 "lives in this repository").
- 2026-12-01: ranking P4 widened to tiers (ranking VISION step 3 "Priors and tiers"); its own owns line, no other project touched.
- 2026-12-01, the human: rating, ranking and deliberation are independent: capability first, each with a page to manage, inspect and use what it holds; none reads another. Ranking's rating prior became stated priors (P4), rating's input dimension was dropped (P7), and triage carries both values as attitudes in its own voice (P5, P8; triage TECHNICAL 2). Specs rewritten in each project on `spec/independent-capabilities`.
- Declined, recorded: triage never writes back to the item source ("not an issue tracker"), the final order is advice ("no decision that binds the team"); rating holds no final order ("no binding votes"); no caller or role confirms a draft ("no agent that signs for a person").

## Open questions

- attitudes TECHNICAL 9 Q1 (owner: the human; blocks nothing now): the attitudes-agg crate is Rust and computenet-next's Python model stays the reference it is checked against ("This shapes computenet-next; the human decides"). P1 builds the Rust crate, which a watane mod needs anyway.
- ST5, several people (owner: the human, through watane): watane V7 asks W1 to W4 (sign a confirmed batch, publish files beside the channel, verify against a channel key, mod-defined kinds on the step 8 data plane) and attitudes Q2 (agent voices inside the person's batch, or a delegated key, which weakens a security check). Traced when ST4 is done.
- Non-blocking defaults inside projects, each with its own proposal: rating Q1 to Q3, ranking Q1 to Q4, triage Q1, deliberation Q1 to Q5 (their TECHNICAL open questions). Their deputies settle or escalate them.

## Routing log

- 2026-12-01 SPLIT round 1 (consults): attitudes, rating, ranking, triage, deliberation, agentic-harness, watane: each its parts in full, the rest one line each (common brief).
- 2026-12-01 SPLIT round 2: attitudes (cassette replay, re-emit), deliberation (Jev via C7), watane (judge account for a second mod; file pick). All settled; nothing to the human.
- Routed: attitudes (P1 ready, full), watane (P10 ready, full; P11 after ST3), rating (P2 after P1; P7 after ST3), ranking (P3 after P1; P4 after P2+P3), triage (P5 after P4; P8 after ST3), deliberation (P6 after ST3), all through Deputy Scissors (one deputy runs every project) with the ledger link. Not routed: agentic-harness (P9 needs nothing new: ledger only), slots and match (incubating, parked, no owns match in ST1 to ST4). Ledger: initiatives/collective-stack.md
