# context-editor: talk to a context

## Intent

- 2026-12-06 (the human, relayed by session "Real-time context editor mod"): "message the active deputy to do proper decomposition/slicing". The project: a watane mod where the person talks (typed or macOS dictation in v0) to a context; each utterance becomes a few changes from a closed set, each citing its utterance; the view is a fold over the log, with versioned fragments, free relation labels, focus, lenses and cuts; a graph pane, a document/cut pane and a replay scrubber. Settled by the human the same day (not to reopen): VB5 is no non-goal (asking first is only the start); a drag is a gesture recorded as a change; who writes policies waits until policies are built; agent turns go through the agent layer; the context lives in the mod's own storage for now; live speech is Later. Vision order of work (context-editor design/VISION.md): "V1, V2, V3 and V8 come first ... V5 follows inside the same prototype ... V6 and V7 come next".

## Stories

| rank | story | demo | demand it builds | status |
|---|---|---|---|---|
| 1 | CE1: Alice types "New project: bike sharing. Vision: anyone unlocks a bike in ten seconds." and sees a project, a vision document, a section and a statement land live, focus on the statement; a functional line lands related by realises (J1) | context-editor's page in the watane app on a real install, her own Claude or ChatGPT plan behind each turn | context-editor E1; agent turn (D-CE1, built), kernel installable (D-CE2) | agreed 2026-12-06; E1 ready on the mock |
| 2 | CE2: "make it thirty" gives the statement version 2; both versions, their difference and both utterances show (J2) | same page | E2 | done on the mock (S408, context-editor#6, 3c180dbd, 2026-12-06); demo waits on A2's release |
| 3 | CE3: the replay control shows the context as it grew; speaking returns to the present (J5) | same page | E3 | done on the mock (S408, context-editor#6, 3c180dbd, 2026-12-06); demo waits on A2's release |
| 4 | CE4: switch to a garden project and back; "drop the map thing" becomes proposals and one question that the answer settles; a failed translation is marked with its cause (J3, J4) | same page | E4 | done on the mock (S409, context-editor#9, 5028f57d, 2026-12-06); demo waits on A2's release |
| 5 | CE5: "say a requirement blocks another when it must land first" and a later utterance draws blocks (J7) | same page | E5 | done on the mock (S409, context-editor#9, 5028f57d, 2026-12-06); demo waits on A2's release |
| 6 | CE6: a lens over the functional document, follow realises, block the garden; compile, reorder "constraints first", copy the text shown (J6) | same page | E6 (copy from a mod page unproven: W-copy) | done on the mock (S410, context-editor#11, b1c7527c, 2026-12-06); demo waits on A2's release |

## Parts

| story | project | part | charter line cited | builds on | fake | status | slices |
|---|---|---|---|---|---|---|---|
| CE1 | context-editor | E1: the mod and J1: append-only utterance log in its own storage, one agent turn per utterance through the kernel's sessions (start, then read the answer from the session's entries, never waiting inside a call), changes from the closed set each citing its utterance, projects, documents, sections and statements, relations with free labels (realises), focus, graph and document panes that show each change land, typed input (dictation into the field). F-LOG-1, F-LOG-3, F-TRN-1, F-TRN-2, F-FRG-1, F-REL-4, F-REL-6, F-FOC-1, F-FOC-2, F-VIEW-1 to 3 | owns "a person changes their context by speaking; what they say becomes the smallest set of edits, removals and creates that matches it"; "each change links back to what the person said ..." | A1 (built); A2 for the demo | yes: need: the kernel has no release yet (A2), and every test and preview of E1 must run without a real plan; tests: C5 conformance, which the mock harness (agentic-harness mock/) passes beside the kernel. Done only with its demo on the released kernel (A2) | done on the mock (S407, context-editor#4, a9f6ef4d, 2026-12-06); CE1's demo waits on A2's release | |
| CE2 | context-editor | E2: versions: F-TRN-3, F-FRG-2, F-FRG-3, F-FRG-4, F-FRG-6 | owns "when a person reconsiders, the fragment gets a new version; the latest version is what a person sees by default" | E1 | as E1 | done on the mock (S408, 3c180dbd) | S408 |
| CE3 | context-editor | E3: replay: F-LOG-2, F-VIEW-4, F-VIEW-5 | owns "... what they said is kept as an append-only log that never changes; the context is a view over it" | E1 | as E1 | done on the mock (S408, 3c180dbd) | S408 |
| CE4 | context-editor | E4: focus switching and ambiguity: F-FOC-3, F-FOC-4, F-TRN-4 to F-TRN-7, F-FRG-5 | never "the context never changes in a way that does not trace back to something the person said or did"; V5 | E1 | as E1 | done on the mock (S409, 5028f57d) | |
| CE5 | context-editor | E5: labels: F-REL-1, F-REL-2, F-REL-3 | owns "the kinds of fragments and the kinds of relations between them are the person's to choose" | E1 | as E1 | done on the mock (S409, 5028f57d) | |
| CE6 | context-editor | E6: lenses, cuts, order, copy: F-LNS-1 to F-LNS-3, F-PCK-1 to F-PCK-5, F-PCK-7 to F-PCK-9; its first task proves copy to the clipboard from the mod's page in the real app (W-copy) | owns "when a person wants something done in an exact way, they define exactly what the agent gets ..."; "what an agent or a person receives is ordered ..." | E1 | as E1 | done on the mock (S410, context-editor#11, b1c7527c, 2026-12-06; W-copy proven in its first task) | S410 |
| CE1 to CE6 | agentic-harness | A1: nothing new: `mods:agent@0.1.0` `sessions` as built (C5): a tool-less text turn in a profile the mod offers and the participant allows; failure as typed `start` errors or `idle {failed}`; the mock harness answers from a script | owns "the capabilities other mods rely on: sessions, asks, consent, limits, resume, both backends" | none | no | done (existing) | |
| CE1 to CE6 | agentic-harness | A2 (narrowed round 2): the kernel and the Claude provider (`claude-code`) published as released mods on a channel, installable in the watane app (v0.1.4 or later), with C5's conformance run against the installed release; ChatGPT needs no separate mod (the kernel's own loop). A separate OpenAI backend mod, a checked provider and a recurring release process stay off | owns "the kernel mods:agent with its console, in this repository"; "the providers, profiles and skills, as mods and offers that others can find, run and derive from" | none | no | agreed (round 2, 2026-12-06, NARROW); publisher: the human's own identity and channel (agentic-harness#271, "My own identity"); sketched in agentic-harness PLAN (#272); in flight (agentic-harness#273, r1) | |
| CE1 to CE6 | watane | W1: nothing new: state storage (get, put, delete; the mod keeps its own key scheme; 4 MiB per value, 256 MiB per mod), live page events, a Call grant on mods:agent | owns "watane adds only the general capabilities that mods cannot provide themselves" | none | no | done (existing) | |

## Demands

| id | from part | to project | what the consumer needs, for which story | contract |
|---|---|---|---|---|
| D-CE1 | E1 | agentic-harness | CE1 to CE6: for each utterance, run one agent turn on the participant's own plan with a prompt the mod composes, read the answer text, show that a turn runs and when and why it failed; no tools, files or shell; a stand-in that answers from a script for tests and previews | C-agent |
| D-CE2 | E1 (its demo) | agentic-harness | CE1 to CE6 demos: the kernel, and the backend for the participant's plan, installable from a published release | C-rel |
| W-copy | E6 | watane | CE6: put the compiled text on the clipboard from the mod's page on a click. Not a demand yet: the consult found no rule against it and no test; E6 proves it first and raises it only if it fails | none yet |

## Contracts

| id | provider | consumer | text | contract tests | status |
|---|---|---|---|---|---|
| C-agent | agentic-harness | context-editor | C5 as built: `mods:agent@0.1.0` `sessions`; `start(key, profile, overlay, input)`, the answer read from the session's `message` entries until the `turn` entry ends `idle`; failure as `start` errors or `idle {failed {error}}`; a profile the mod offers and the participant allows | C5 conformance (case 86, AGT-J7), run against the kernel and the mock harness | agreed (round 1, 2026-12-06) |
| C-rel | agentic-harness | context-editor | the kernel (and the Claude provider) is installable from a published release and exports `mods:agent@0.1.0` `sessions` as C5 says | the C5 conformance suite against the installed release | agreed |

## Decisions

- 2026-12-06, decompose (Deputy Scissors): one story per journey, ranked by the vision's order of work (V1, V2, V3, V8; then V5; then V6, V7). J3 and J4 form one story (both V5). E2 and E3 may run beside each other after E1 (the context-editor consult); E5 is small and may go before E4. Every story's first unbuilt feature is E1, so E1 goes first.
- 2026-12-06, decompose: E1 builds on the mock harness (the fakes rule: need, the kernel unreleased, and tests without a plan; confidence, the mock passes C5's conformance suite). Done only with its demo on the released kernel.

## Open questions

- the human: who publishes the agent layer's release (A2), under which identity and on which channel; asked through a human-gate issue in agentic-harness.
- watane / context-editor: copy from a mod page (W-copy), proven in E6.

## Routing log

- 2026-12-06 ~15:50 UTC (Deputy Scissors, decompose new initiative): INTENT + SPLIT. Consult round 1: context-editor ACCEPT E1 to E6, NEED none beyond C-agent; agentic-harness ACCEPT A1, flags no release (D-CE2); watane ACCEPT W1 nothing new, flags clipboard untested. Routed: context-editor (E1 ready on the mock: its deputy is me, sketch in its PLAN.md); agentic-harness (A2 round 2). Not routed: watane (nothing new; W-copy only if E6 fails), other projects (no owns match). Ledger: initiatives/context-editor.md
- 2026-12-06 ~16:00 UTC (Deputy Scissors): round 2 agentic-harness NARROW A2 to kernel + claude-code provider (remainder needed by no story, so it stands). Routed: agentic-harness (A2 agreed, its deputy is me; waits on the human's publisher answer); context-editor (S407 sketched for E1). Not routed: watane (nothing new).
- 2026-12-06 ~16:25 UTC (Deputy Rock): the human answered agentic-harness#271 "My own identity" (option a). A2 sketched in agentic-harness factory/PLAN.md (PR #272); its real publish is the human's one command on their Mac.
- 2026-12-06 ~17:25 UTC (Deputy Rock): STATUS E1 done on the mock (S407, context-editor#4). E2 and E3 ready; one slice S408 in context-editor (same page). Routed: context-editor (its deputy is me; S408 sketched). Not routed: agentic-harness (A2 unchanged, in flight), watane (nothing new). Ledger: initiatives/context-editor.md
- 2026-12-06 ~18:15 UTC (Deputy Paper): STATUS E2 and E3 done on the mock (S408, context-editor#6, 3c180dbd). Next ready: E5 (small) and E4, each built on E1 only; CE2/CE3 demos on the released kernel wait on A2. Ledger: initiatives/context-editor.md
