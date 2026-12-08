# async-first: component-model futures and streams, and durable workflows

**Proposed, not adopted.** Drafted by the session that wrote watane's design S434
([watane#523](https://github.com/civic-tech-pioneer/watane/pull/523)), at the deputy's request, for the
decompose skill to adopt, change or reject. Decompose stays the sole writer once it adopts this file.
Projects: watane, system-one, agentic-harness, attitudes, rating, deliberation, context-editor, gateway; ranking and
triage for the version bump only.

## Intent

2026-12-08, the human, in the sync session (watane `spec/LOG.md`, [watane#521](https://github.com/civic-tech-pioneer/watane/pull/521)):

> I would very much like to stick to an idiomatic Rust/WASI style of communication and not put something custom next to it if we don't need to.

> It's async design first, then safety can come after.

> we don't need durable workflow steps for everything. We should just have the option to make durable workflows.

> I feel like this is a rather big re-design. And I want it to be done properly.

On workflows across mods: "I imagine that I will want to exchange workflows also across mods. Which
options allow that possibility?", then "LGTM, proceed" on a library in each mod, one shared workflow
interface, and a runner mod later.

Hold (watane `factory/PLAN.md`, 2026-12-08): no new slices on host streams, the call limits, host
durable requests or system-one's start/poll/expiry until the design lands.

## Stories

| rank | story | demo | demand it builds | status |
|---|---|---|---|---|
| 1 | AF1: Bo opens a question in deliberation, closes the page and quits watane mid-round; when he opens watane again the round goes on from its last finished step, and the judge's answer arrives without any polling | deliberation's page on a real install, the app quit and reopened between steps | watane A0 to A6, system-one M1, deliberation M4 | proposed |
| 2 | AF2: Alice watches an agent session live in the console and answers its ask; the console and the kernel use no host streams | the agentic-harness console on a real install | watane A3, A4, agentic-harness M2 | proposed |
| 3 | AF3: a rating run by an agent rater finishes with one awaited call, not a start and a read loop | rating's showcase page | agentic-harness M2, attitudes and rating M3 | proposed |
| - | AF4: Alice's judge reaches Jev through her gateway (collective-stack ST7b), built on `wasi:http` and the new host directly | as ST7b | watane A4, watane#480's any-HTTPS-host grant, request scopes (F-VAULT-4), gateway | proposed; ST7b's own ledger row stays the owner |

## Parts

| story | project | part | builds on | status |
|---|---|---|---|---|
| all | watane | A0: component-model async off explicitly, with a test (watane#513) | none | proposed |
| all | watane | S433: fuel and time removed (O-1, decided), sketched in watane factory/PLAN.md | none | proposed |
| all | watane | A1: probe of the wasmtime and guest facts S434 relies on; picks the wasmtime release and the guest target | A0 | proposed |
| all | watane | A2: spec changes from S434 (spec 4, 6, 9, 11; host 6, 7, 19; pkg 4.7; dev; app 19) | A1 | proposed |
| all | watane | A3: host core: I1, async exports, sync-export lock, `state.commit` and `conflict`, cross-mod pipes with cut-off, page adapter | A2 | proposed |
| AF2, AF4 | watane | A4: `watane:host@0.2.0` agent surface: `session`, `toolset`, `agent-access`, `accounts.send`, `wasi:http`; streams hub removed | A3 | proposed |
| all | watane | A5: dev template, Harness fakes and contract tests for async functions | A3 | proposed |
| AF1 | watane | A6: `watane-durable` and `watane:workflow@0.1.0`, allowlisted | A3, A5 | proposed |
| AF1 | system-one | M1: the judge as `async func`; budgets as the mod's own counters; 24-hour retention dropped | A4, A5 | proposed |
| AF2, AF3 | agentic-harness | M2: kernel, providers and console on 0.2.0; `sessions.run` as an async call | A4, A5 | proposed |
| AF3 | attitudes, rating, context-editor | M3: async role runs and agent turns | M2 | proposed |
| AF1 | deliberation | M4: judge and roles as a durable workflow per round | M1, M2, A6 | proposed |
| all | watane and every mod | R: the release that drops `watane:host@0.1.0`; mods re-released; the demo unpinned | M1 to M4 | proposed |

## Contracts

| id | provider | consumers | text | status |
|---|---|---|---|---|
| C-host2 | watane | every mod | `watane:host@0.2.0`, S434 section 1.3 | proposed (Door C, C1) |
| C-wf | watane (`watane-durable`) | any mod with a durable workflow; deliberation first | `watane:workflow@0.1.0`, S434 section 4.3 | proposed (Door C, C6) |
| C8-async | system-one | deliberation | `judge: async func(request) -> result<verdict, judge-error>` | proposed |
| C5-async | agentic-harness | attitudes, rating, deliberation, context-editor | `sessions.run` as an async call, `attach` as a stream | proposed |

## Open questions

- the human: Door H point H1, turning on component-model async in the sandbox, is answered
  ("Yes, option (a)", [watane#526](https://github.com/civic-tech-pioneer/watane/issues/526)): on after
  A1, in A3, on the newest patched wasmtime. H2, gateway's VISION forwarding lines, is answered
  ("Yes, edit it", [watane#527](https://github.com/civic-tech-pioneer/watane/issues/527)); the edit
  landed in [gateway#2](https://github.com/civic-tech-pioneer/gateway/pull/2). No Door H point is open. O-1 is decided ("Remove fuel and time, keep memory.", watane#521); its
  removal slice S433 is watane's own, before A3.
- Door C points C1 to C11 of S434 are accepted: the human said "lgtm" on 2026-12-08 after a summary that
  named C2, C3 and C9 ([watane#528](https://github.com/civic-tech-pioneer/watane/issues/528)).

## Routing log

- 2026-12-08 (S434 design session): proposed with watane#523, after Codex approved the design in round 5. Not routed: decompose routes once it
  adopts this file.
