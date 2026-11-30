# Spec system: proposal

Written 2026-11-23, from five research reports in this folder (`10` document content, `20`
consistency and maintenance, `30` obligation language, `40` decision ladder, `50` work decomposer;
each cites its sources). This file is the synthesis; the reports hold the evidence and detail.

## 0. Your decisions first

Four points change a rule you set or depart from your own proposal. Everything else below follows
from the research and needs no decision.

**Answered 2026-11-23: the human chose the recommendation on all four** (1 yes, 2 yes, 3 always a
proposal, 4 ledger and need-to-know).

1. **Costly-to-undo questions settled by deliberation.** Today every costly-to-undo answer goes to
   you. Proposed: Claude and Codex settle them when deliberation reaches a rational conclusion
   (defined in 5.4), and the decision is listed first in your next report so you can veto it while it
   is cheap. This is what you asked for; it loosens today's deputy rule.
2. **Codex for deliberation runs locally, read-only** (`codex exec -s read-only`). Deliberation
   reads documents and writes text; it needs answers in seconds against the exact commit. Codex
   Cloud through the browser pane costs minutes per turn and starts from `origin/main`. This reads
   "nothing runs on the Mac" as covering teams, builds and checks, not a read-only reasoning call.
   Fallback: a Codex Cloud task in ask mode.
3. **Vision motivation sentences.** A new functional concept needs its motivation in the vision.
   Proposed: the agent always *proposes* that vision sentence and you approve it. The alternative is
   letting the agent add a motivation sentence on its own when it changes no goal, non-goal or
   boundary, and reporting it.
4. **The decomposer keeps projects informed by need, not by broadcast.** Your proposal kept every
   project session in the loop of every message. The research says that will break (section 6.1).
   Proposed instead: a shared ledger file, short consults instead of live subsessions, and a
   need-to-know test per message (6.2).

## 1. What belongs where

### 1.1 One home per fact

A fact lives in the document whose change would make it false. An agent applies these tests in
order before writing anything (report 10, section 2):

1. **Record test.** It says when, by whom, in which slice, or that something is built or answered:
   a record (`PLAN.md`, `LOG.md`, a decision file), never a contract.
2. **Code test.** A change inside one part could alter it without anyone outside noticing: code and
   its `//!` line.
3. **Rebuild test.** It would be false if the product were rebuilt on other technology: TECHNICAL.
4. **Redesign test.** It would be false if the behaviour were redesigned to reach the same goals
   another way: FUNCTIONAL. Otherwise: VISION.
5. **Observer test** (when 3 is in doubt): a user or caller can observe it without the source, and
   it names no technology: FUNCTIONAL. A visible number belongs there; the reason for the number
   belongs in TECHNICAL.
6. **Scope test.** It concerns more than one subsystem, or the whole product: project document.
   Otherwise the subsystem's. A flat project has only project documents.

### 1.2 The documents

| | Must contain | Must not contain |
|---|---|---|
| **Project VISION** | one-paragraph statement (for whom, what, unlike what); problem and why now; numbered goals `V1..` (outcomes for kinds of people); non-goals, each one a requirement could violate; observable success criteria | technology, formats, part names, requirement ids, slice ids, status, links to lower documents; a goal phrased as a feature |
| **Project FUNCTIONAL** | terms table; requirements with stable ids, EARS-shaped (one trigger, one response), grouped by area, each area citing the goals it serves; journeys naming the requirements they exercise | part names, formats, protocols, libraries, signatures, test paths, plan steps |
| **Project TECHNICAL** | constraints; the parts (name, reason to exist, depends on) and dependency rules; flows between parts; security model; decisions in force, each with reason and cost to undo; "not designed yet" list | a subsystem's signatures; build status; decision history; behaviour that FUNCTIONAL lacks |
| **Subsystem VISION** | a responsibility charter (1.3) | technology, types, section numbers of any TECHNICAL |
| **Subsystem FUNCTIONAL** | terms new to this part; requirements with prefixed ids (`net:F-SYNC-3`) tracing up; its offer to other parts as behaviour; scenarios naming requirements | restated project facts (cite them by id); behaviour outside its charter |
| **Subsystem TECHNICAL** | public interface (signatures only here); formats it owns; behaviour per requirement; security properties; provides and needs; test plan; decisions | "notes (built)", answered-question narratives, per-stage diaries: an answered question becomes a rule, its story goes to a record |

Each lower document adds a kind of statement, never a goal: FUNCTIONAL adds actors, terms,
triggers and limits; TECHNICAL adds mechanisms and reasons, never observable behaviour. Templates
for all six are in report 10, section 7.

### 1.3 Subsystem vision as a charter, and the placement test

A subsystem exists because the project TECHNICAL decided the split, so its vision must agree with
its row in the project's parts table and name the project goals it serves. Its sections:

- **Mission**: "`<name>` is the one place that `<verb> <object>`".
- **Role**: one or two stereotypes (information holder, service provider, coordinator, controller,
  interfacer, structurer).
- **Responsibilities**: 3 to 9 lines, "knows / does / decides `<object>`", each in exactly one charter
  of the project.
- **Secrets**: what it hides that may change, without technology names.
- **Never**: each line names who owns it instead, or the project non-goal that forbids it.
- **Collaborators**, **Goals served**, **Success**.

**Placement test** for a piece of work: it goes where exactly one charter owns it and none forbids it.
Several own it: the charters overlap, fix them (decision ladder). None owns it: widen the charter
whose secret shares its reason to change, or propose a new subsystem with a draft charter. Moving a
responsibility between charters is never a rung-1 decision. A flat project runs the same test against
its one vision; the decomposer runs it with project charters (6.3). One test, three levels.

## 2. The language of rules and statements

### 2.1 Obligation: a closed, lowercase vocabulary

Both vendors now say capitals and emphasis cause over-triggering and that a rule with its reason
generalises better; models also strip hedges when they rewrite text (report 30, section 1). So:

| Word | What the agent may do |
|---|---|
| **must** / bare imperative / scoped "always" | Do it. Deviate only with the rule owner's approval. If you cannot comply, take the option that keeps the others open and escalate. |
| **must not** / never / do not | The same, inverted. |
| **should** / by default / prefer | The default. Deviate when this case has a reason the rule did not foresee, and record it. Effort, cost or taste is not a reason. |
| **should not** / avoid | The same, inverted. |
| **may** | Free choice, no record. |
| **need not** | Not required (replaces the ambiguous "may not"). |
| **can** | Able or possible, never permission. |
| **unless / except** | The complete list of exceptions. |

No "shall", no capitals, no bold for weight. In specs, a present-tense statement of what the product
does is a decided requirement, so EARS requirements read "When X, watane does Y" or use "must";
"may" and "can" about a person describe what the product allows. Rule shape: `[When <scope>,] <actor>
<word> <action>[, unless <closed list>]: <reason as a fact>.` A must that guards something also says
what to do once it is broken.

### 2.2 Certainty: a separate axis

- **decided**: unmarked, the default.
- **assumed**: `(assumed)` or `(assumed: how it is checked)`. Work may build on it; anything costly to
  undo checks it first.
- **open**: an `O-n` entry in the document's `## Open` list with its options; inline `(open: O-3)`.
  It carries no obligation word, and only what keeps the options open gets built.

An obligation is only as certain as the fact under it.

### 2.3 Setting levels from conversation

The maintaining agent maps your words by what they mean to allow, not by the word itself. In this
very brief, "should be compatible with either" meant must, and "a narrowing should generally be
fine" meant may.
- It records the level your words clearly carry. If two fit, it records the weaker one, marks it
  `(assumed)`, and asks at the end of its turn.
- It never strengthens a level without your words. It may weaken certainty on evidence, but it never
  weakens obligation on its own.
- It asks before changing any must, any security check, or any vision statement.

Report 30 sections 4 and 6 hold the mapping table, the paste-ready key and an 11-point reviewer
checklist. Its audit found 9 of 28 current rules in the deputy skill and watane's `AGENTS.md` worded
at the wrong level. Two examples: "Never let a slice wait idle", which is unbounded, and "Codex
builds two slices in three", where the rule as written gives three in four.

## 3. Consistency across the documents

### 3.1 Definition

A lower document L is consistent with the one above it, H, when:
- **Grounded.** Every item of L has a parent in H. This is the "unsurprising" half.
- **Covered.** Every item of H has a child in L, or an entry in L's "not designed yet" or "later"
  list. This is the "strictly more" half.
- **Refining.** L narrows H and never contradicts it, widens it or weakens an obligation.
- **Same words.** A term means in L what H defines it to mean.

The same holds from project to subsystem.

### 3.2 New concepts, your example as rules

A new concept is a new actor, object, capability, outside party, named limit, or (in TECHNICAL
only) interface, format or boundary that is in no glossary at its level or above. Synonyms, parts and
means are not new concepts. The rules:

- **C1.** A new functional concept must have a vision parent that motivates it. The parent need not
  name the concept. If no parent exists, the change carries a proposed vision sentence.
- **C2.** A new functional concept must have a technical section that realises it, or an entry in
  "not designed yet". The maintaining agent never invents the design: the how is the foreman's.
- **C3.** A new technical interface, format or boundary needs a functional parent.
- **C4.** A new subsystem concept must fall inside that subsystem's charter. Otherwise it is a
  placement question.

### 3.3 Links: enough to check, light enough to keep

- Ids go on vision goals (`V1`) and boundaries (`VB1`), and on functional requirements
  (`F-<AREA>-n`).
- Each functional area heading cites the goals it serves: `(serves V5, V6)`.
- Each technical section carries `Realises: F-RUN-*`, or `Realises: –` plus its motivation.
- Each term is defined in exactly one terms table, at the highest level that uses it.
- Ids are never reused or renumbered.
- Subsystem ids are prefixed. `factory/config.toml` `[spec]` lists the levels and, for a hierarchical
  project, its `subsystems`.

Per-sentence ids were rejected: their maintenance cost is what kills traceability in practice. Links
inferred by an LLM alone were rejected too: link recovery reaches about F1 0.8, and every miss is a
silent gap.

### 3.4 The change protocol (conversation to documents)

1. **Classify** each part of your message: decision, preference, question, example, or thinking
   aloud. Only decisions and preferences become statements. When unsure, ask; never guess upward.
2. **Extract** each statement with its target document, obligation, certainty, whether it was said or
   inferred, and your verbatim words.
3. **Impact set**: the ids it links to, every use of each term it touches, and a small LLM pass over
   item titles. Only items in that set are edited.
4. **Draft one change set** across every file in the impact set:
   - upward edits, into a vision, are proposals (decision 3);
   - downward gaps become "not designed yet" entries;
   - renames are applied everywhere;
   - a statement being replaced is shown as replaced, never silently overwritten.
5. **Check** the change set (3.5).
6. **Show you** a statement table (id, document, old to new, level, said or inferred, your words),
   then the questions, then the diff. While you are at the keyboard, nothing is committed before you
   have seen it.
7. **Commit** by path, and append to `LOG.md`.

Your words go into an append-only `LOG.md` beside the documents (and into the commit message), never
into the contracts. A literal agent would read a chatty quote as a rule.

### 3.5 The check

- **`spec-lint`, a script** run in every gate and in CI. It checks that ids are unique and resolve,
  coverage in both directions, `serves` and `Realises:` lines, one definition per term, words outside
  the vocabulary, and links. It also lists candidate new terms.
- **Judgment checks, an LLM**, always pairwise and small, never "read all six documents":
  - J1: a candidate term is a new concept, a synonym, a part or a means;
  - J2: the parent motivates the child;
  - J3: the child contradicts or weakens the parent;
  - J4: a sibling conflict;
  - J5: an item falls inside its charter;
  - J6: a term drifts from its meaning;
  - J7: cross-axis tension.

  Each finding quotes both spans, and the script drops any finding whose quotes are not found in the
  files. A severe finding needs a second judge from the other vendor before it counts.
- **Accepted tensions** go in `ACCEPTED.md` and are not reported again until either side changes.
- **Calibration**: a seeded fixture with known defects measures the checker whenever its prompts
  change.

## 4. Skills

Split by act, not by document. One skill per document would give overlapping triggers and repeat the
consistency rules three times.

| Skill | Use | Writes |
|---|---|---|
| `spec-change` | You state a decision or preference about why, what or how. The deputy answers a question with a fact the spec lacks. | contracts, `LOG.md`; vision edits only as proposals |
| `spec-check` | On demand; called by `spec-change` before it shows a change, and by the deputy before it sketches a slice | a findings report only |
| `spec-adopt` | Once per project, or when a flat project gains subsystems | ids, `serves` and `Realises:` lines, merged glossaries, `LOG.md`, `[spec]` in the config; as one PR |

They share reference files, which are the criteria from sections 1 to 3:
- `references/vision.md`, `functional.md`, `technical.md`;
- `references/language.md`, the obligation key;
- `references/links.md`.

`spec-lint` is plain shell, so a cloud foreman runs it without plugins. `sync.sh` copies it and
`spec-check` into each project. The deputy calls `spec-change` where it now says "the build team
edits the spec that owns the fact", and runs `spec-check` on changed specs before each sketch.

## 5. The decision ladder

### 5.1 Classify first, by facts, never by feeling

Verbalised confidence in LLMs sits at 80 to 100% and is overconfident, so "I'm not sure" would never
fire. Before deciding, an agent writes three things.

**Door**, how hard the decision is to undo:
- **H**, human only:
  - a vision change at any level;
  - weaker security;
  - deleting data a person made, or data that cannot be restored;
  - an act outside the repositories (publishing, messages, money, accounts);
  - a new or archived project.
- **C**, costly to undo:
  - an interface between parts or projects;
  - a public interface;
  - a format on disk or on the wire;
  - a hard-to-leave dependency;
  - narrowing what a person can do.
- **none**: everything else.

**Fit**, the clauses it follows and every clause against it. This needs one search per document
level, not memory.

**Kind**: judgement, fact or rule.

### 5.2 The three rungs

1. **Decide alone** when Door is none, at least one clause supports the decision and none is found
   against it, and no earlier record left the question to you. Write one line: the decision, the
   clause it follows, and how to undo it. A two-way question of fact is settled by trying it, not by
   arguing.
2. **Deliberate** when any of these hold:
   - Door is C;
   - clauses pull both ways, including a cross-axis conflict;
   - it is a judgement whose options change different documents;
   - the build and review teams deadlock for three rounds.

   Meanwhile the option that keeps the others open is built, so nothing waits idle.
3. **Ask you** when any of these hold:
   - Door is H (deliberation may run first, to shape the brief);
   - deliberation ends without a rational conclusion;
   - a costly question of fact cannot be settled by a probe;
   - an open point blocks a build slice.

   Escalating "to be safe" is not allowed; a rung-3 question names the rule that sent it.

**A cross-axis conflict**, for example project TECHNICAL against a subsystem VISION, goes through
four steps:
1. Check the conflict is real: quote both clauses, and fix whichever is stale.
2. Trace each clause up to the project goal it serves.
3. Add a third option that honours both.
4. Deliberate. A conclusion that keeps every vision clause stands. One that needs a vision changed
   comes to you.

### 5.3 Deliberation (Claude and Codex)

There is no LLM judge, and no fixed proponent or critic role. Research found judges prefer their own
model's text, and assigned roles turn into theatre.

1. **Frame** (Claude): the question, the clauses quoted in full, Door, Fit and Kind.
2. **Blind positions**: each side, without seeing the other's, lists its options, its choice, and the
   arguments for and against, each linked to a clause or to evidence. Codex also checks the framing.
3. **Merge** into one IBIS-style tree, each argument marked by whether it tells the options apart.
4. **Cross-examination**: each side steelmans the option it rejected, attacks its own choice, and
   chooses again. A side that changes its choice must name the argument that moved it; a change
   without one counts as conformity.
5. **At most one more round**, and only if a new argument came in. The cap is 3 Codex calls per
   question.

### 5.4 A rational conclusion

All six must hold; otherwise the question comes to you.
1. Both sides end on the same option.
2. Every change of mind names its cause.
3. No unanswered argument against the chosen option that tells the options apart.
4. Every vision clause is kept, and no H class is touched.
5. Any deciding fact is backed by evidence (repository, test, primary source), not by both models
   believing it.
6. Each option was steelmanned by a side that did not choose it.

On a C-class question, a guard against shared bias: blind disagreement that ends in agreement only
because one side moved without new evidence goes to you. The two vendors' models make correlated
errors, so their agreement alone is weaker evidence than it looks.

### 5.5 The record, and what you receive

**Records.** Rung 1 is one line in `PLAN.md`. Rungs 2 and 3 each get a file
`factory/decisions/D<nnn>-<slug>.md`, holding:
- a small front matter (trigger, door, documents, whether the blind positions agreed, outcome, your
  answer);
- both blind positions, verbatim;
- the tree;
- the six-condition check.

At each deputy handover, the deputy scans the records. A trigger seen three times, or any veto from
you, becomes a proposed spec rule.

**Your brief**, under 400 words, readable with no other document open:
- the question and the recommendation;
- what happens if you don't answer;
- the context in plain words, with no ids;
- the conflict;
- each option's strongest case, the strongest objection to it, and its cost to undo;
- what Claude and Codex found.

Report 40, section 5.2 has a worked cross-axis example.

## 6. The work decomposer

### 6.1 What holds up and what breaks in your proposal

**Sound:**
- explicit routing;
- the home registry;
- the intent tracked above the split;
- the round limit;
- you deciding when two projects claim the same work.

**Breaks:**
- **Every project in the loop of every message.** Token cost grows with every turn: an illustration
  with 4 projects and 30 messages comes to about 5.6M input tokens. Context rot degrades each agent,
  and focused prompts beat full ones by a wide margin. Each project anchors on the proposed split and
  on the other projects' parts.
- **The tools don't support it.** Claude Code can't hold a live subsession per project for a whole
  initiative: agent teams are experimental, and cloud sessions can't reply by message.
- **Prior art moved the same way.** MetaGPT dropped broadcast for subscriptions for exactly this
  reason.

**Two holes:**
- **The narrowing rule.** It lets project A grow project B's part without B agreeing.
- **"Over-claim goes to the user"** would interrupt you for claims that have no basis at all.

### 6.2 What to share: the test you asked for

Send a message to project P only if it changes:
- what P must deliver;
- what P may assume from another part; or
- whether P's part is still needed.

Everything else goes in the ledger, and P reads it there if it wants. A project gets the other
projects' contracts with it and the decisions that bind it, never their internals. When in doubt, send
a one-line pointer to the ledger instead of the full text.

| Class | Goes to |
|---|---|
| INTENT (the goal, or a change to it) | every project in the initiative, your words verbatim |
| SPLIT (the decomposition) | every project: its own part in full, the others one line each |
| CONTRACT (an interface between two parts) | its two parties only, identical text |
| SCOPE (narrow, widen, decline, give back) | the parts whose coverage moves |
| DECISION (binds more than one part) | the parts it binds |
| QUESTION / ANSWER | the owner of the fact; you if it is vision-level |
| STATUS | the ledger; a consumer only on done, impossible or no longer needed |
| INTERNAL | nobody outside the project |
| AMBIENT (thinking aloud) | parked under Open questions |
| GAP (no project covers it) | you, as a new-project proposal |

### 6.3 The design

- **Registry.** `projects.toml` gains a charter per project: `status`, `owns`, `never`, `provides`,
  `consumes`, copied from the project's vision, with `charter_from` set to the vision commit it was
  copied from so a stale copy is detected. Subsystem charters stay in the subsystem visions, and each
  project's deputy routes among them. Every level uses the same format with its own router, so flat
  and hierarchical projects both work.
- **Alignment.** Each message is classified and matched against the charters; a full vision is read
  only to break a tie. Every turn ends with a routing line, including what was *not* routed and why.
- **Ledger.** One file per initiative, `initiatives/<slug>.md`, with the decomposer as its only
  writer. It holds:
  - your intent, verbatim;
  - 2 to 5 whole outcomes, so the intent stays tracked above the split;
  - the parts, each citing the charter line it rests on;
  - contracts, decisions, open questions, and a routing log.
- **Negotiation.** At most two rounds. Replies use fixed verbs, each citing a charter line: ACCEPT,
  NARROW, WIDEN, DECLINE, NEED.
  - An uncited claim is rejected without asking you.
  - A narrowing is fine only if the remainder fits inside a part another project already agreed to,
    without growing it, or that project accepts the growth.
  - Only a charter overlap (two charters own it) or a gap (none does) comes to you.
  - An agreed part can later be given back only through a SCOPE message, which reopens only the parts
    affected.
- **Reopening** happens when any of these hold:
  - a message matches a charter outside the initiative;
  - a message contradicts a contract;
  - a whole outcome has no part;
  - a project gives back its part or reports it impossible;
  - a part stalls.
- **Project agents are short consults**, started in the project's own folder so they load its
  `AGENTS.md`. They are not long-lived subsessions. An agreed part becomes an entry in that project's
  `PLAN.md`, and the deputy builds it under its existing rule for slices that span projects.
  Status comes back through the ledger.

### 6.4 First version

**Build:**
- hand-written charters for the three registered projects;
- a `/decompose` skill in the home repository;
- one added deputy rule for initiative parts;
- a failure log of the times you override a route or a split.

**Leave out until the failure log shows a need:**
- live subsessions and agent teams;
- automatic charter regeneration;
- routing from the top straight to subsystems;
- deliberation inside negotiation;
- match scores;
- archived projects in matching.

## 7. Where the reports disagreed, and what I chose

- **"shall" in EARS (report 10) vs never "shall" (report 30).** I chose one vocabulary: EARS shape,
  present tense or "must".
- **A fixed precedence order (watane `AGENTS.md`: fix the lower one at once) vs judgement for
  cross-axis conflicts.** The order holds along one chain; cross-axis conflicts go to the ladder.
  `AGENTS.md` needs that rewording (report 30, rule 23).
- **Vision edits.** Report 20 makes them proposals always; your own ladder would let a low-risk one
  through. That is decision 3.

## 8. What this means for watane, later

Report 10, section 6 and report 20, section 0 score watane's documents:
- **Strong:** "never" lines that name an owner, "Goals served" tables, EARS in `net/FUNCTIONAL.md`,
  and V and F ids.
- **Weak:**
  - records inside contracts: slice ids in the project TECHNICAL, and "notes (built)" in
    `net/TECHNICAL.md`, the main reason it runs to 10.5k words;
  - technology in subsystem visions (iroh, trait);
  - TECHNICAL citing F-ids only seven times, so coverage can't be checked;
  - no explicit responsibilities or secrets in any charter.

`spec-adopt` would fix these as one PR, once the skills exist.
