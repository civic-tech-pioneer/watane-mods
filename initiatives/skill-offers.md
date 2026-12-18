# skill-offers

Ledger of the decompose skill (sole writer). Opened 2026-12-18 by Deputy Scissors, for the need
agentic-harness S575 named W-SKILL-CONSENT (agentic-harness design/TECHNICAL.md section 15).

## Intent

- 2026-12-18, from agentic-harness design/FUNCTIONAL.md AGT-F-2 (the skill half; the profile half
  was async-first M2c): a participant adopts skills that other mods offer, sees their full content
  first, and no session uses a skill the participant did not adopt.

## Stories

| rank | story | demo | demand it builds | status |
|---|---|---|---|---|
| 1 | SK1: a mod offers a skill; Alice sees its content in the console, adopts it, and the watane app asks her, in words that say "skill", before the kernel stores it; sessions that name it can call it. Removing it asks her the same way | the watane app with agentic-harness's console, on Claude and on OpenAI | D-SK1 (watane's skill consent question) | done 2026-12-18 (W watane S580; H agentic-harness S576; demo checked by the S576 user-sim on the native kernel, ACCEPTED; the hosted rc.2 journeys ran in the build, a real-install run is not recorded) |

## Parts

| story | project | part | charter line cited | builds on | fake | status | slices |
|---|---|---|---|---|---|---|---|
| SK1 | watane | W: before an agent stores or removes a skill, the person is asked in the app, in words that name a skill, and sees its local name and, for a store, the kernel's summary as untrusted plain text of at most 4 KiB; the answer reaches the kernel as agent-access answers do; refusal is distinguishable from a profile refusal; dev's fake access answers cover both questions so cloud teams can test. How it is carried and the WIT version are watane's to design | V5: "Each authority is explicit, minimal and visible, and the person can withdraw it." | none | no | agreed 2026-12-18 (round 1 ACCEPT); done 2026-12-18 (watane S580, PR #871, 1e8b10a7; in the unreleased host 0.2.0, released with the next 0.2.0 candidate) | S580 |
| SK1 | agentic-harness | H: skill offers built (S576): offers collected, shown in full, adopted on the participant's answer, stale on change, no offering mod named; the kernel builds the summary and asks through W | owns "the providers, profiles and skills, as mods and offers that others can find, run and derive from" | W merged and released in a watane build the kernel can target | no | agreed (S575 design, merged 2ceef21b); done 2026-12-18 (agentic-harness S576, #380, fa8aa9ca, on watane v0.2.0-rc.2) | S576 |

## Demands

| id | from part | to project | what the consumer needs, for which story | contract |
|---|---|---|---|---|
| D-SK1 | H | watane | SK1: the person is asked before a skill is stored or removed, in words that name a skill, with its local name and, for a store, the kernel's summary (at most 4 KiB, untrusted text) | C-SK1 |

## Contracts

| id | provider | consumer | text | contract tests | status |
|---|---|---|---|---|---|
| C-SK1 | watane | agentic-harness | Watane asks the person before a skill is stored or removed, naming it a skill, showing the local name and, for a store, the kernel's summary as untrusted text of at most 4096 bytes (over it: the same too-large result as other questions). The answer reaches the kernel as an agent-access answer; a refusal is told apart from a profile refusal. The kernel builds the summary and asks only from its own page; watane never builds or checks its meaning. Dev's fake access answers serve both questions | owned by watane: host and app tests of both questions, runnable with dev's fake answers | agreed 2026-12-18 |

## Decisions

- 2026-12-18 (Deputy Scissors): no fake for H. No story needs the kernel half before watane's
  question exists, and the question is a security-visible consent word; S576 waits for W.
- 2026-12-18: the WIT version and release of W are watane's deputy's call (the consult found
  `question` in host/wit/v0.2.0; whether 0.2.0 is frozen decides 0.2.x or 0.3.0).

## Open questions

- (settled 2026-12-18 by S580) A refused skill item reads `{"type":"consent-refused","what":"skill-store:<name>"}` (or `skill-remove:<name>`); a granted one has no `what`.

## Routing log

- 2026-12-18 Deputy Scissors (decompose): SPLIT W -> watane (full; ready), H -> agentic-harness
  (full; builds on W); CONTRACT C-SK1 -> watane, agentic-harness (identical). Round 1 consult:
  watane ACCEPT W (V5), NEED from H: kernel builds the summary and asks only from its own page,
  which S575's design already says. No round 2 needed. Routed: both via this deputy (the watane
  rotation runs both). Not routed: every other project (its VISION owns none of it). Ledger:
  initiatives/skill-offers.md
- 2026-12-18 Deputy Scissors (decompose, STATUS): W done (watane S580, #871). H ready once a watane 0.2.0 candidate carries it. Routed: agentic-harness (via this deputy). Not routed: others (no change).
- 2026-12-18 20:15Z Deputy Paper (decompose, STATUS): H done (agentic-harness S576, #380, fa8aa9ca); SK1 done; the initiative's last story is done: initiative done. Routed: nobody (no part depends on H). Not routed: watane (W unchanged), others. Ledger: initiatives/skill-offers.md
