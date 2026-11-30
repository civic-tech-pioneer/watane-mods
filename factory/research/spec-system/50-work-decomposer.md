# 50: Work decomposer: critique and design

Part 3 of the spec-system research (brief: `00-context.md`). Written 2026-11-23.

## Summary

The proposal is sound in what it guards: explicit routing, a home registry, the original intent
kept above the split, a round limit, and the human deciding over-claims. It will break where it
relies on conversation to hold the state. Every message goes to every project, and project
subsessions are kept alive and fed everything. That costs tokens that grow faster than the
number of messages. It wears down each agent's attention (context rot). It anchors each project
on the decomposer's proposal and on other projects' parts. And the tools Claude Code has today
do not support it well.

The recommended design keeps the human's structure but changes three things:

1. **State lives in a ledger file, not in sessions.** Project agents are consulted, not kept in
   the loop, and they read the ledger when they need it.
2. **Messages are routed by class, on a need-to-know test.** A message goes to a project only
   if it changes what that project must deliver, what it can assume from another project, or
   whether its part is still needed.
3. **Responsibility is settled by charters, not by negotiation skill.** Each registry entry
   holds a short charter taken from the project's vision. A claim that cites no charter line is
   rejected without bothering the human. Only two charters that both claim something (or none
   that does) reach the human.

## 1. Critique, point by point

### 1.1 "Every message is held against my projects" (alignment phase): sound, if it is cheap

Classifying each message and naming where it goes is the *routing* workflow of Anthropic's
"Building effective agents": classify an input, then direct it to a specialised follow-up
([Anthropic, 2024](https://www.anthropic.com/engineering/building-effective-agents)). It is
sound if matching costs little.

The proposal leaves open what the message is matched against. Reading each project's vision for
every message would cost N reads per message. A short *charter* per project in the registry
makes matching one pass over a few thousand tokens. The charter says what the project owns,
what it never does, and its interfaces. Watane already writes these: `net/VISION.md` has
"Boundaries: what `net` must never become". The brief also asks every subsystem vision to state
"what it is and is not".

### 1.2 "Sends the full context ... together with its proposed decomposition": partly sound

*For* full context: Cognition's two principles are "share context, share full agent traces" and
"actions carry implicit decisions". Their Flappy Bird example shows two subagents given the same
task making incompatible assumptions
([Cognition, 2025](https://cognition.com/blog/dont-build-multi-agents)).

*Against* it, read carefully: Cognition's fix is to *avoid* splitting one piece of writing work,
not to broadcast more. Here the split already exists: separate repositories with separate owners.
The place where implicit decisions collide is the **interface between parts**. So the cure is to
make each interface an explicit contract that both sides receive word for word, not to give each
project the other projects' conversations.

Anthropic's own multi-agent system says the same from the other side. A delegated agent needs
"an objective, an output format, guidance on tools and sources, and clear task boundaries", and
vague boundaries produced duplicated work. They also warn that domains "needing shared context
or many dependencies" are a poor fit for multi-agent work
([Anthropic, 2025](https://www.anthropic.com/engineering/multi-agent-research-system)). Cross-project
work has few dependencies, and they sit at the interfaces. That is why it can work, but only if
the interfaces are explicit.

Teamwork theory agrees. In Grosz and Kraus's SharedPlans, a group needs mutual belief in the
*group recipe* and each member's commitment that the whole succeeds. Members need not know each
other's sub-plans: individual sub-plans may stay private
([Grosz & Kraus 1996, *Artificial Intelligence* 86(2)](https://u.cs.biu.ac.il/~krauss/data/articles/1-s20-0004370295001034-main.pdf)).
That is the formal version of "every project understands the whole context and its part". It
needs the whole *recipe* (the intent and the split), not the whole *conversation*.

### 1.3 Anchoring on the proposed decomposition: a real risk

LLMs show anchoring: their answers move toward hints they are given, and the usual prompt fixes
(chain of thought, "ignore the hint", reflection) do not remove the shift
([Lou & Sun 2024](https://arxiv.org/abs/2412.06593);
[Huang et al. 2025](https://arxiv.org/abs/2505.15392)).

A project agent handed "your part is X" tends to accept X. Then the counter-proposal round, the
point of the design, produces little. A project agent that sees other projects' parts in detail
also tends to design toward them, or to pull their concerns into its own part.

Remedy: the reply must ground each claim in a line of the project's own charter or vision
(section 3.4). The project still sees the proposal, so rounds are not wasted. It must also state
what its own charter says about the request before it accepts.

### 1.4 Negotiation and counter-proposals: the round limit is right, the failure modes need naming

The proposal is a contract net: announce, bid, award
([Smith 1980, IEEE Trans. Computers C-29(12)](https://doi.org/10.1109/TC.1980.1675516)). Its
known problems carry over:

- **Eager commitment**: in the original contract net, commitment happens at the bidding stage,
  and the protocol does not handle circumstances that change later
  ([Sandholm & Lesser, leveled commitment](https://jmvidal.cse.sc.edu/lib/sandholm02a.html)).
  Leveled commitment fixes this with an explicit, priced way to decommit. Translated here: a
  project may later give back part of its agreed work, but only through a declared *scope change*
  that reopens only the affected parts.
- **Over-bidding / eager bidding**: an agent bids on more than it can carry when many
  negotiations run at once ([Schillo, Fischer & Kray 2001](https://publikationen.sulb.uni-saarland.de/handle/20.500.11880/25282)).
  An LLM's helpfulness makes over-claiming likely ("we could also host that"). The charter test
  stops it.
- **Loops**: LLM group chats need explicit stop conditions. AutoGen's selector chat tells users
  to add one "to avoid infinite loops"
  ([AutoGen docs](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/selector-group-chat.html)).
  Claude Code's cross-session messaging throttles fast loops but says slow loops "can exchange
  thousands of messages" ([Claude Code docs](https://code.claude.com/docs/en/cross-session-messaging)).
  Two rounds, then the human, is the right limit. It must count *rounds of the whole
  negotiation*, not messages per pair.
- **Inter-agent misalignment** is one of three failure categories in the MAST study of
  multi-agent LLM systems; the others are specification and verification failures
  ([Cemri et al. 2025](https://arxiv.org/abs/2503.13657)). Evidence on *which* misalignments
  dominate in cross-repository work is thin. Treat the protocol below as a hypothesis and log
  where it fails.

### 1.5 The narrowing rule: right idea, one hole

"A narrowing is fine if it widens into an already agreed decomposition" is a *coverage
invariant*: after the change, every piece of the intent still has exactly one owner. That is
correct. The hole: it lets project A grow project B's part without B. "B already covers the rest"
holds only if the rest lies *inside what B agreed to*. If B's part must grow, A has assigned work
to B, which is the over-claim the human wants to see, in reverse. Fixed rule in 3.4.

### 1.6 "Taking over responsibilities another project sees itself fit for is a conflict for the user": too many interruptions

Most such clashes are not real conflicts. One side's claim simply has no basis in its own
charter. Only a *charter overlap* (both charters claim it) or a *charter gap* (none does) is a
defect in a vision. That is the kind of decision the human reserves. Everything else the
decomposer can settle by reading the charters, and it records why. This fits the decision
ladder (`00-context.md` section 2): low risk and in line with the visions means decide; a gap or
an overlap means change a vision, so it goes to the human.

### 1.7 "Added as a subsession, kept in the loop of all communication": the part that will break

- **Cost.** Anthropic measured multi-agent systems at about 15 times the tokens of a chat
  ([Anthropic, 2025](https://www.anthropic.com/engineering/multi-agent-research-system)).
  Broadcasting adds to that. Each of k project sessions takes in every message *and keeps it*,
  so the input it re-reads grows with every turn.

  An illustration (assumed sizes, not measured): 4 projects and 30 messages, with about 3k
  tokens per message plus the proposal. Each session reaches about 90k tokens of context, and
  the summed input comes to about 4 × 3k × (1+…+30) ≈ 5.6M tokens before caching. Need-to-know
  routing typically reaches one or two projects per message, and with a ledger the sessions do
  not accumulate.
- **Context rot.** Across 18 models, accuracy falls as input grows, even on simple tasks.
  Distractors make it worse, and the harm adds up. Focused prompts of about 300 tokens beat full
  ones of about 113k ([Chroma, "Context Rot"](https://www.trychroma.com/research/context-rot)).
  Information in the middle of a long context is used worst
  ([Liu et al., "Lost in the Middle"](https://arxiv.org/abs/2307.03172)). Irrelevant context
  measurably distracts models ([Shi et al. 2023](https://arxiv.org/abs/2302.00093)). Another
  project's internals are exactly that kind of irrelevant but plausible distractor.
- **Prior art chose filtering.** MetaGPT moved from broadcast to a shared pool with role-based
  subscriptions because "sharing all information with every agent can lead to information
  overload" ([Hong et al., MetaGPT](https://arxiv.org/html/2308.00352v7)). LangGraph's supervisor
  offers `last_message` instead of `full_history` for the same reason
  ([langgraph-supervisor](https://github.com/langchain-ai/langgraph-supervisor-py)).
- **The tools.** Claude Code has three options, and none supports a live subsession per project
  for a whole initiative:
  - *Agent teams* are experimental. They allow one team per session, teammates cannot spawn
    teammates, and in-process teammates do not survive `/resume`.
  - *Subagents* do not load the target project's `CLAUDE.md`.
  - *Cross-session messages* are plain text, never the sender's history. A cloud session cannot
    reply with `SendMessage` to another machine
    ([agent teams](https://code.claude.com/docs/en/agent-teams),
    [subagents](https://code.claude.com/docs/en/sub-agents),
    [messaging](https://code.claude.com/docs/en/cross-session-messaging)).

  Every build team here runs in a cloud, so conversation cannot be the channel back. A file or a
  PR can.

### 1.8 What is missing from the proposal

- Where the state lives. Anthropic's lead agent saves its plan to memory because long contexts
  get truncated. Their subagents write outputs to storage and pass back references, which avoids
  a "game of telephone"
  ([Anthropic, 2025](https://www.anthropic.com/engineering/multi-agent-research-system)).
  Magentic-One keeps a *task ledger* (facts, guesses, plan) and a *progress ledger* (who does
  what, is it done). It re-plans when progress stalls
  ([Microsoft Research](https://www.microsoft.com/en-us/research/articles/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/)).
- When a part is finished, impossible or no longer needed. Joint-intention theory obliges a
  member who finds the shared goal achieved, impossible or irrelevant to make that known to the
  team ([Cohen & Levesque, "Teamwork"](https://courses.cs.umbc.edu/771/papers/cohen96.pdf)).
  That obligation gives three of the message classes below.
- How the decomposer and the existing deputy split the work (section 3.7).

## 2. What to share with whom

### 2.1 The test

The test answers the human's question directly. For each message and each project in the
initiative, ask:

> **Send it to project P only if it changes (a) what P must deliver, (b) what P may assume from
> another part, or (c) whether P's part is still needed. Otherwise it goes in the ledger only,
> and P reads it there if P wants it.**

Two corollaries:
- **Interfaces, not internals.** A project gets another project's *contract* (what crosses
  between them) and *decisions that bind it*, never that project's design or internals.
- **Push the change, let them pull the rest.** The ledger is a blackboard, a shared store that
  members read when they need to (Nii, ["Blackboard Systems", *AI Magazine* 7(2), 1986](https://ojs.aaai.org/aimagazine/index.php/aimagazine/article/view/537)).
  A pushed message carries a reference to the ledger line, not a copy.

### 2.2 Message classes

The decomposer must classify each incoming message (from the human or a project) into one or
more of these. A message that mixes classes is split.

| Class | Example | Who receives it | Form |
|---|---|---|---|
| **INTENT**: the goal, or a change to it | "I want readers to comment on posts" | every project in the initiative | the human's words **verbatim** plus the ledger diff. Paraphrase loses meaning (Cognition), and intent is short |
| **SPLIT**: the decomposition is proposed, agreed or reopened | "blog-based: comment UI; watane: signed comment objects" | every project in the initiative | its own part in full; the other parts one line each |
| **CONTRACT**: an interface between two parts is proposed or changed | the comment object's fields and who signs it | the parties to that interface only | full text, identical for both sides |
| **SCOPE**: narrow, widen, decline, decommit | "watane will not store comments" | the decomposer; then the parts whose coverage moves | in full to affected parts, one ledger line for the rest |
| **DECISION**: a choice that binds more than one part | "comments are moderated by the author only" | each part whose deliverable or assumptions it changes (test 2.1) | full, with its reason |
| **QUESTION / ANSWER** | "Can a comment be edited?" | the owner of the fact only; the human if it is vision-level | full; when the answer settles something, it becomes a DECISION |
| **STATUS**: progress, slice merged | "provider slice S12 merged" | the decomposer (ledger); a consumer only on *done / impossible / no longer needed* of a part it depends on | one line |
| **INTERNAL**: how a project builds its part | crate layout, test plan | nobody outside the project | stays in the project |
| **AMBIENT**: thinking aloud, chit-chat, meta | "hmm, maybe later also likes" | nobody, until it becomes INTENT or DECISION; parked under *Open questions* | ledger line, if anything |
| **GAP**: no charter covers it | "and a mobile app" | the human, as a new-project proposal | self-contained proposal (3.6) |

Default: when unsure whether a message passes test 2.1 for a project, **send a one-line pointer
to the ledger** rather than the full text. A pointer costs little and keeps unneeded detail out
of the project's context, which matters because of the context rot findings above.

## 3. Recommended design

### 3.1 The registry

`projects.toml` stays the single registry. Each entry gains a charter, so matching never needs
to read a full vision.

```toml
[watane]
path = "../watane"
remote = "https://github.com/civic-tech-pioneer/watane"
status = "active"            # active | archived | incubating (vision drafted, not adopted)
vision = "spec/VISION.md"    # the source the charter is taken from
charter_from = "3f2a9c1"     # commit of the vision the charter was copied from
owns = [                     # 3 to 7 lines in the vision's words (lines below illustrative)
  "a local host that runs other people's mods sandboxed",
  "signed channels: publishing and verifying mods and their releases",
]
never = [                    # the vision's own "never" or boundary lines
  "a hosted service someone must operate",
]
provides = ["mod ABI (wit)", "watane-dev CLI"]   # interfaces others may consume
consumes = []
```

Rules, as they would appear in the skill:

- A charter **must** be copied from the project's vision. It is a derived summary, and the
  vision wins.
- When `charter_from` is behind the vision's latest commit, the decomposer **must** re-derive the
  charter before relying on it. A changed `owns` or `never` line is reported to the human in one
  line.
- A project whose vision has no explicit responsibilities and boundaries **should** get them
  added through its vision-maintenance skill (part 1), not invented in the registry.
- **Hierarchy:** the registry holds only *project* charters. Subsystem charters live in each
  subsystem's own vision, and the project's deputy routes among them. Every level uses the same
  format ("owns, never, provides, consumes"), but each level has its own router. That is why the
  design works unchanged for flat and for hierarchical projects.

### 3.2 The alignment phase (per human message)

1. The decomposer **must** classify the message (2.2) and match its content against every
   active charter's `owns`, `never`, `provides` and `consumes`. It **may** read a full vision
   only to break a tie between two charters.
2. It **must** end each turn with a routing line, including what it did *not* route and why:
   `Routed: watane (CONTRACT C2 change, full); blog-based (ledger pointer). Not routed: agentic-harness (no owns match). Ledger: initiatives/comments.md`.
3. When the human says a route is wrong, the decomposer **must** fix the ledger and **should**
   record a one-line routing correction. Repeated corrections for the same project mean its
   charter is wrong, and the charter gets fixed, not the routing habit.

### 3.3 The ledger

There is one file per initiative, in the home repository: `initiatives/<slug>.md`. Its single
writer is the decomposer, the same pattern as "One writer on main".

```markdown
# <initiative>
## Intent                  (the human's words verbatim, dated; each revision appended)
## Whole outcomes          (2-5, checkable by a user on the real programs, across all parts)
## Parts                   (project | part | charter line cited | status | slices)
## Contracts               (id | provider | consumer | text | status: proposed/agreed/changed)
## Decisions               (binding more than one part; reason; who decided)
## Open questions          (owner; waiting on whom)
## Routing log             (one line per message: class, recipients, form)
```

The **Whole outcomes** keep the intent tracked above the split. Someone checks the parts
against them: the decomposer, when the last part merges. Each part maps to at least one whole
outcome. A whole outcome with no part is a coverage gap.

### 3.4 Negotiation protocol (contract-net style, at most two rounds)

**Round 1: call.** For each matched project, the decomposer sends:
- the intent, verbatim;
- the whole split, one line per part;
- that project's part in full;
- the contracts it is party to.

The reply **must** use exactly these verbs, one per item:

- `ACCEPT <part>`, citing the charter line that makes it this project's work;
- `NARROW <part> -> <what stays>; remainder -> <where>`;
- `WIDEN <claim>`, citing a charter line;
- `DECLINE <part>`, citing a `never` line or the absence of an `owns` line;
- `NEED <contract>`: what it needs from another part.

A claim without a charter or vision citation is invalid, and the decomposer **must** reject it
without asking anyone. Before it replies, the project agent **must** state in one line what its
own charter says about the request. This counters anchoring (1.3).

**Round 2: revised split.** The decomposer applies the valid replies and sends the revision only
to the parts it changed. Then it settles each item by these rules:

- **Narrowing** is accepted without the human only if the remainder falls *inside a part another
  project already agreed to, without growing it*, or that project ACCEPTs the growth in this
  round.
- **Widening** into what another project's charter `owns` is a **charter overlap**: it goes to
  the human.
- **Declined work** that no charter owns is a **gap**: it goes to the human as a new-project
  proposal (3.6), or as an `owns` line added to an existing vision.
- A clash where only one side cites its charter is **not** a conflict. The cited side wins, and
  the decomposer records why under Decisions.

**After two rounds**, every unsettled item goes to the human in the decision-ladder form: the
context in plain words, the options, and the strongest argument for each. Work that does not
depend on the open item starts meanwhile (the deputy's "never let a slice wait idle").

**Later changes (leveled commitment).** An agreed part may be given back or changed only through
a `SCOPE` message with a reason. That reopens only the parts whose coverage moves, with the same
two-round limit.

### 3.5 Detecting that the split no longer fits

The decomposer **must** reopen the affected parts when any of these holds:
- a human message's content matches a charter that is not yet in the initiative;
- a message contradicts an agreed contract or decision;
- it adds a whole outcome that no part covers;
- a project sends `SCOPE` (decommit), or reports a part *impossible* or *no longer needed*;
- the same part has been in flight without a merged slice for longer than the deputy's
  time-and-value rule allows. This is Magentic-One's stall check, at slice granularity.

### 3.6 A new project

When no `owns` line matches and the work is not a `never` of an existing project, the decomposer
**must not** assign it. It **must** propose a new project to the human, with:
- a draft charter;
- a one-page draft vision: why, who, owns, never;
- the nearest existing project and why it does not fit.

The human's approval is always required. On approval, the project enters the registry as
`incubating`.

### 3.7 Decomposer and deputy: who does what

| | Decomposer (home repository, one session per initiative) | Deputy (per project) |
|---|---|---|
| Reads | the registry charters, the ledger, a vision only to break a tie | its project's VISION, FUNCTIONAL, the costly-to-undo parts of TECHNICAL, its PLAN.md |
| Owns | the intent, the split, the contracts, coverage, routing, the whole outcomes | its project's slices, its PLAN.md, its specs (through build teams) |
| Writes | `initiatives/<slug>.md` only | its project's `PLAN.md`; its specs through PRs |
| Never | sketches slices, edits a project's PLAN.md or specs, talks to build teams | changes another project's part or a contract on its own |

- **The project agent in negotiation is a short consult, not a long-lived subsession.** For each
  call, the decomposer starts a fresh agent rooted in the project. It **should** be a session
  started in the project's folder, so it loads the project's `CLAUDE.md` and `AGENTS.md`. A
  subagent briefed to read `<P>/AGENTS.md` and the vision is acceptable in version 1. It
  answers with the verbs of 3.4 and ends. Its memory is the ledger plus the project's own
  documents.
- **On agreement**, the agreed part becomes an entry in the project's `PLAN.md`: an *Initiative
  part* with a link to the ledger, and the contracts copied verbatim. From then on the project's
  deputy plans it like any other work, under its existing "Slices that span projects" rule
  (provider first, or the consumer fakes the provider). The decomposer **must not** duplicate
  that rule.
- **Back-channel:** the deputy reports done, impossible, no longer needed and scope changes by
  writing to the ledger, through a PR on the home repository or a line in its own PLAN.md that
  the decomposer reads. It does not use cross-session messages, which cloud sessions cannot
  answer. The decomposer **may** use `SendMessage` to wake a deputy session on the Mac.
- A slice question that changes a contract is a cross-project decision. The deputy already
  escalates "an interface between parts or projects". With an initiative open, it **must** send
  that question to the decomposer, which asks the other party before the human.

## 4. The smallest first version

Build:
1. **Charters for the three registered projects**, written by hand from their visions into
   `projects.toml` (`status`, `owns`, `never`, `provides`, `consumes`, `charter_from`).
2. **A `/decompose` skill in the home repository**, covering classification (2.2), the routing
   line (3.2), the ledger file (3.3), one round of calls to consult subagents with the reply
   verbs, then one revision round, then the human (3.4), and the new-project proposal (3.6).
3. **One rule added to the deputy:** an initiative part in `PLAN.md` links the ledger, copies
   its contracts verbatim, and reports done/impossible/scope change there.
4. **A failure log.** One line each time the human overrides a route or a split. Review it after
   about five initiatives. Its job is to test the hypotheses this report could not back with
   evidence (1.4).

Leave out until needed:
- Live project subsessions kept in the loop, and agent teams. Add them only if consults
  measurably miss context that the ledger cannot carry.
- Automatic charter regeneration. A staleness check against `charter_from` is enough.
- Routing to subsystems from the top. Each project's deputy does that.
- Cross-vendor deliberation inside negotiation. Use the decision ladder only for items that
  survive two rounds.
- Numeric match scores, pub/sub infrastructure, per-project subscriptions. The test in 2.1 is
  the subscription.
- Archived projects in matching. Match them only when the human names them.

Evidence is thinnest on how often charter-cited negotiation settles responsibility without the
human, and on how much consults lose compared with live sessions. The failure log in step 4 is
there to measure both.
