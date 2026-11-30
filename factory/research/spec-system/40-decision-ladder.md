# 40. The decision ladder: decide alone, deliberate, ask the human

Research report for part 2 of the brief (`00-context.md`). It proposes a replacement for section 5
("Questions: decide or escalate") of `factory/skills/deputy/SKILL.md`, the same rule for the foreman
and any agent that maintains the documents, and the record and brief formats that go with it.

Obligation words below are used in one sense only: **must** / **must not** (a rule; breaking it is a
defect a reviewer reports), **should** (the default; departing from it needs a written reason in the
record), **may** (allowed, the agent's choice, no reason needed).

## 1. What the research says, in brief

**Reversibility is the first axis, not confidence.** Bezos's 2015 shareholder letter splits decisions
into Type 1 (one-way doors: "consequential and irreversible or nearly irreversible", decided slowly
with consultation) and Type 2 (two-way doors: reversible, decided fast by small groups), and warns
that organisations wrongly apply the heavy process to Type 2 decisions
([2015 letter, as reported](https://www.businessinsider.in/jeff-bezos-there-are-two-types-of-decisions-to-make-and-dont-confuse-them/articleshow/51706758.cms);
restated in the [2016 letter](https://www.geekwire.com/2017/full-text-annual-letter-amazon-ceo-jeff-bezos-explains-avoid-becoming-day-2-company/);
[summary](https://rufuspollock.com/post/jeff-bezos-fast-high-quality-decision-making)). Google SRE
treats change as the main cause of outages and answers it with staged rollout, fast detection and
safe rollback, i.e. it makes doors two-way and limits blast radius
([SRE book, Appendix B](https://sre.google/sre-book/service-best-practices/);
[twenty years of SRE lessons](https://sre.google/resources/practices-and-processes/twenty-years-of-sre-lessons-learned/)).
The factory already has the right instinct: the deputy's "costly to revert" list (an interface between
parts or projects, a public interface, a format on disk or on the wire, a security boundary) and
"build the option that keeps the others open" are a blast-radius rule. What it lacks: deletion,
external acts (publishing, messages, money) and changes to a vision document, which watane's
`AGENTS.md` already reserves for the human ("ask the human only to go against a vision document or to
weaken a security check").

**Self-reported confidence is a weak trigger.** Verbalised confidence of LLMs clusters at 80 to 100%
and is overconfident ([Xiong et al., ICLR 2024](https://arxiv.org/abs/2306.13063)); post-training
reduces calibration ([OpenAI GPT-4 research post](https://openai.com/index/gpt-4-research/);
[Tian et al., EMNLP 2023](https://arxiv.org/abs/2305.14975), who find verbalised confidence better
than token probabilities in RLHF models but not restored; [Leng et al. 2024](https://arxiv.org/pdf/2410.09724)
on reward models favouring confident answers). Models do carry usable signal about what they know
([Kadavath et al. 2022](https://arxiv.org/abs/2207.05221)), but it generalises poorly to new task
kinds, which is what a spec conflict is. Xiong et al. find consistency across samples beats a stated
number. So "not confident" must be defined by observable signals, never by the agent's feeling.

**Debate helps less than its reputation.** Du et al. found multi-agent debate improves factuality
and reasoning ([ICML 2024](https://arxiv.org/abs/2305.14325)); Liang et al. showed self-reflection
locks into its first answer ("degeneration of thought") and that a judge favours the side built on its
own model ([EMNLP 2024](https://arxiv.org/abs/2305.19118)). Later benchmarks found debate does not
reliably beat self-consistency or ensembling at equal cost ([Smit et al., ICML 2024](https://proceedings.mlr.press/v235/smit24a.html);
[Zhang et al. 2025](https://arxiv.org/abs/2502.08788), who name model heterogeneity as the one thing
that consistently helps). Agents defer to each other: inter-agent sycophancy collapses disagreement
early and can lower accuracy below one agent ([Yao et al. 2025](https://arxiv.org/abs/2509.23055);
[Wynn et al. 2025](https://arxiv.org/pdf/2509.05396)). LLM judges prefer their own text
([Panickssery et al., NeurIPS 2024](https://arxiv.org/abs/2404.13076)). And heterogeneity is not
independence: errors of different providers' models are strongly correlated, more so for the
strongest models ([Kim et al., ICML 2025](https://proceedings.mlr.press/v267/kim25e.html)). Evidence
on *design* debates (as opposed to QA benchmarks) is thin: nearly all of this is measured on questions
with a known answer.

**Structure beats talk.** IBIS (issues, positions, arguments; [Kunz and Rittel 1970](https://en.wikipedia.org/wiki/Issue-based_information_system))
and QOC (questions, options, criteria; [MacLean et al. 1991, doi 10.1080/07370024.1991.9667168](https://dblp.uni-trier.de/rec/journals/hhci/MacLeanYBM91.html))
make rationale explicit; Heuer's analysis of competing hypotheses adds the key move: rate evidence by
*diagnosticity* (does it tell the options apart?) and try to refute options, not confirm one
([Psychology of Intelligence Analysis, ch. 8](https://www.cia.gov/resources/csi/static/Pyschology-of-Intelligence-Analysis.pdf)).
MADR's "decision drivers" and "considered options with pros and cons" are the lightweight record form
([MADR](https://adr.github.io/madr)).

**Briefs for a busy decider:** bottom line up front ([BLUF, AR 25-50](https://en.wikipedia.org/wiki/BLUF_(communication)));
narrative prose with full sentences rather than bullet fragments, because it is "easy for the author
and hard for the audience" otherwise ([Amazon narrative memos](https://www.inc.com/carmine-gallo/jeff-bezos-bans-powerpoint-in-meetings-his-replacement-is-brilliant.html)).

**Consequences for this factory.**
1. Trigger each rung by checkable facts (door class, clauses in conflict, documents touched), not by
   "I feel unsure".
2. Deliberation is worth its cost only when it is cross-vendor, starts blind (independent positions
   before either sees the other), is structured as a tree, and has no LLM judge.
3. Agreement is evidence only when reached independently and only for judgement questions; for
   factual questions ("is X fast enough?") two models agreeing is shared bias until a probe settles it.
4. Some classes never stop at deliberation, however well it goes: the human said they accept a
   rational conclusion, but their own `AGENTS.md` keeps vision changes and weaker security for them.

## 2. The ladder, as skill rules

This replaces deputy section 5. The foreman uses rungs 1 and 2 inside its slice and sends rung 3 to
the deputy; a document-maintenance agent uses the same ladder for edits.

### 2.1 Classify first

Before deciding, the agent **must** write three facts about the decision (in its head for rung 1, in
the record for rungs 2 and 3):

- **Door.** Which one-way classes it touches, from this list, or `none`:
  - **H (human only)**: a change to a VISION document (a goal, a boundary, a non-goal, the order of
    work), at any level; weakening a security check or boundary (the config's `boundaries`); deleting
    data a person made or that cannot be restored; an act outside the repositories (publishing to a
    registry, a message to a person, spending money, creating an account); a new project or
    archiving one.
  - **C (costly to undo)**: an interface between projects or subsystems; a public interface (CLI,
    API, file the person edits); a format on disk or on the wire; a dependency that is hard to leave
    (a protocol, a storage engine, a licence); a change to FUNCTIONAL that removes or narrows what a
    person can do.
  - **none**: everything else, including all code inside one subsystem and any spec text that only
    records what code already does.
- **Fit.** The clauses it follows, cited by document and section, and every clause at any level that
  argues against it. The agent **must** search the documents for the terms the decision touches
  before claiming "no clause against": one search per document level, not memory.
- **Kind.** `judgement` (a trade-off the specs leave open), `fact` (an answer exists and could be
  measured: speed, size, whether a library does X), or `rule` (a spec clause already decides it).

### 2.2 Rung 1: decide alone

An agent **may** decide alone only when all of these hold:
1. Door is `none`.
2. Fit names at least one clause it follows and no clause against it; or Kind is `rule`.
3. It does not settle a question that a record under `factory/decisions/` left to the human.

Then it **must** write one line under `Deputy decisions` (deputy) or in its report (foreman): the
decision, the clause it follows, and `undo: <how>`. It **should not** ask anyone. A fact question
that is two-way **should** be settled by trying it (a test, a probe task), not by argument.

### 2.3 Rung 2: deliberate

An agent **must** deliberate (section 3) when any of these hold and rung 3's hard triggers do not:
1. Door is `C`.
2. Fit lists clauses on both sides: two documents disagree, including a cross-axis conflict
   (below).
3. Kind is `judgement`, there are at least two viable options, and they differ in which documents
   they change.
4. The build and review teams disagree on the same finding for the third round (deputy, today's
   rule), or a slice reaches its round cap.

A Door `C` decision that does not block **should** still follow today's rule: the build team builds
the option that keeps the others open while deliberation runs. Nothing waits idle on a deliberation.

**Cross-axis conflicts.** Two orders meet: by axis (vision > functional > technical) and by level
(project > subsystem). When a project TECHNICAL clause clashes with a subsystem VISION clause, the
orders point opposite ways, and on purpose no fixed rule picks. The agent **must** then:
1. Check it is real: quote both clauses. If one is stale (code and other documents moved on) or the
   clash dissolves on a careful reading, fix the stale one; that is rung 1 when Door is `none`.
2. Trace each clause up: which project VISION goal does the subsystem boundary protect, and which
   project FUNCTIONAL need does the TECHNICAL clause serve? Write both chains in the record.
3. Look for a third option that honours both (another subsystem takes the job, a narrower
   interface, a later step). Such an option is usually there; it **must** be in the tree.
4. Deliberate. If the conclusion keeps every VISION clause as written, the conclusion stands
   (rung 2). If it needs a VISION clause changed, it goes to rung 3 with the deliberation as its
   brief, because a vision change is class H.

### 2.4 Rung 3: ask the human

The agent **must** escalate when any of these hold:
1. Door includes `H`. Deliberation **may** run first to shape the brief; it never replaces the
   answer.
2. A deliberation ended without a rational conclusion (3.4).
3. Kind is `fact`, Door is `C`, and no probe within one task can settle it.
4. A draft spec's open point blocks a build slice (today's rule).

It **must not** escalate a decision that only passes rung 1 or 2 "to be safe": every needless
question spends the human's attention. A rung 2 conclusion on a Door `C` decision **must** be listed
first in the next report to the human, with its record, so they can veto while it is still cheap.

This is one deliberate change to today's deputy rule, and it is the human's call: today every
costly-to-revert answer goes to the human; under this ladder a Door `C` decision that deliberation
settles is taken and reported, which is what the human asked for ("If they can come to a rational
conclusion, I accept their conclusion").

## 3. The deliberation protocol

### 3.1 Roles

- **Steward**: the agent that met the issue (usually the deputy, Claude). It frames the issue, runs
  the steps, writes the record, and copies the other side's text verbatim. It is a party, not a judge.
- **Counterpart**: Codex, in a fresh context, given the same documents.
- **No LLM judge.** A third model judging would carry self-preference and the same correlated errors;
  the stopping rule (3.4) is mechanical instead.

Fixed proponent and critic roles **should not** be used: assigning one side to argue for an option it
does not hold produces theatre, and a fixed critic tends to concede under pressure. Each side instead
takes both roles, on different options, in different steps.

### 3.2 Steps and round limits

1. **Frame** (steward). The issue as one question; the clauses quoted in full with their paths;
   Door, Fit, Kind; the decision drivers (what the specs say matters here). No options yet.
2. **Blind positions** (both, independently). Each, without seeing the other: lists the options it
   sees (at least two, including one that changes no document if any exists), its choice, and for each
   option the arguments for and against, each argument linked to a clause or a piece of evidence. The
   steward **must** write its own position to the record before it reads Codex's.
3. **Merge** (steward). One tree: union of options, union of arguments, each tagged with who raised it.
   Mark each argument's *diagnosticity*: does it tell options apart, or hold for all of them?
4. **Cross-examination, round 1** (both). Each side receives the merged tree and **must**: write the
   strongest case for the option it did not choose (steelman), then attack its own chosen option with
   its strongest objection, then state its choice again. A changed choice **must** name the argument
   node that changed it; a change without one is recorded as conformity and does not count.
5. **Round 2** only if the choices still differ, the stopping rule says so, and a new argument entered
   in round 1. Round 2 is the last. There is no round 3.

Cost bound: at most 3 Codex calls per issue (blind, round 1, round 2), each with a word limit
(about 800 words out). More than two deliberations in one slice means the slice sketch is unclear:
the deputy **should** re-sketch it instead of deliberating a third time.

### 3.3 The tree

Written as Markdown in the record, in IBIS and QOC terms:

```
Q  <the question>
   clauses: <path §n "quoted text"> ...
   drivers: <what matters, each traced to a clause>
O1 <option>  changes: <documents> door: <none|C|H> undo: <how and cost>
   + <argument> [<who>, <clause or evidence>, diagnostic: yes|no]
   - <argument> [<who>, ...]  status: open | rebutted by <ref> | accepted cost
O2 ...
Positions: blind: claude O1, codex O2; r1: claude O1, codex O1 (moved by O2-a3); r2: -
```

### 3.4 Stopping rule: a rational conclusion

The deliberation **has** a rational conclusion when all hold:
1. Both sides choose the same option at the end of the last round run.
2. Every change of choice named the argument node that caused it.
3. Every *diagnostic* argument against the chosen option is `rebutted` (with a reference) or
   `accepted cost` by both sides. An `open` diagnostic con blocks.
4. The chosen option keeps every VISION clause as written and every Door H class untouched.
5. If the issue has a factual premise that decides it, that premise is backed by evidence from the
   repository, a test, or a primary source, not by both models believing it.
6. Each option was steelmanned by a side that did not choose it.

Anything else goes to the human, with the tree as the brief's source. Two conditions upgrade trust:
agreement already in the blind round (independent), and a steelman by the dissenting side that added
no new diagnostic con.

### 3.5 Guards against shared bias and sycophancy

- **Blind first.** Independent positions before exchange; agreement counted only when it survives
  steps 4 and 5 with named reasons.
- **Disagreement is data.** Blind disagreement on a Door `C` issue that ends in agreement only
  after one side moved without new evidence goes to the human.
- **Facts are not voted on.** A `fact` premise both models share is treated as untested.
- **Same documents, no summaries.** Both sides read the clauses verbatim, not the steward's
  paraphrase; the steward's framing is checked by Codex in step 2 ("is the question framed fairly?").
- **No authority cues.** The prompt to Codex **must not** say which option the steward prefers or that
  the steward is the deputy.
- **Fallback is weaker.** If Codex is down, a fresh Claude subagent with no context **may** stand in,
  but the record says so, and a Door `C` conclusion reached that way goes to the human as well:
  same-model agreement is not independent.

### 3.6 Where Codex runs

**Local `codex exec`, read-only, for deliberation.** Deliberation reads documents and writes text; it
builds nothing, runs no tests and touches no repository. It needs a synchronous call with a
capturable answer, in seconds, with the exact files at the exact commit:
`codex exec -C "$P" -s read-only -o "$out" "<prompt>" </dev/null`. Codex Cloud through the browser
pane costs minutes per turn, needs the pane signed in, returns its text only on a task page that must
be scraped, and starts from `origin/main`, which may not hold the slice's text under discussion.
"Nothing runs on the Mac" was written to keep teams, builds and checks off the laptop; a read-only
reasoning call is the deputy's own thinking with another vendor, comparable to the deputy reading
files. This reading is the human's to confirm, as every factory change is. If they decline it, the
fallback is a Codex Cloud task in ask mode (no code change) via the pane, with round limits unchanged.

Inside a slice, a disagreement between the teams **should** use the PR itself: the review team is
already the other vendor; the deputy adds a brief asking both sides for the tree's steps 2 and 4.

## 4. The record

- **Rung 1**: one line under `Deputy decisions` in `PLAN.md`, as today, plus the clause it follows
  and `undo:`.
- **Rungs 2 and 3**: a file `factory/decisions/D<nnn>-<slug>.md`, committed to `main` by the deputy
  by path (it is a record, like `DONE.md`), and one line under `Deputy decisions` or `Waiting on the
  human` that links it. It holds: a front matter for pattern finding, the frame, both blind positions
  verbatim, the tree, the stopping-rule check (each of the six conditions, yes or no), the outcome,
  the spec edits it caused (the fact itself **must** go into the document that owns it; the record
  keeps only why), and later the human's answer or veto.

```yaml
id: D017
date: 2026-11-23
rung: 3            # where it ended
trigger: cross-axis # door-C | cross-axis | doc-conflict | judgement | team-deadlock | H-class
door: [H]          # classes touched
docs: [spec/TECHNICAL.md#5, net/VISION.md#boundaries]
blind_agree: false
rounds: 1
codex: local       # local | cloud | absent
outcome: escalated # concluded | escalated
human: pending     # accepted | vetoed | answered-<option>
```

- **Patterns.** On each handover (deputy section 8) the deputy **must** scan the records since the
  last one: a `trigger` and `docs` pair seen three times, or a human veto of a rung 2 conclusion,
  becomes a proposal to the human for a spec rule or a ladder change (the factory's existing
  "three times" friction rule). A rate of rung 3 escalations above about two per week per project
  **should** be reported with its triggers: either the specs are missing a rule, or the ladder is too
  timid.
- Records are records (`AGENTS.md`): a later agent **may** cite one for why, and **must not** cite
  one as the rule; the rule lives in the spec it changed.

## 5. The human's brief

### 5.1 Template

```
<Question as one sentence a newcomer understands.>
Recommendation: <option> (<one clause why>). If you do nothing: <what happens by when>.

Context. <3 to 6 sentences: what the project is, the part involved, what is being built, why
the question came up now. Every name is explained once; no ids, slice numbers or file paths in
the prose (they go in "Sources").>

The conflict. <The two rules or needs that pull apart, quoted or paraphrased in plain words, and
what each protects.>

Options.
A. <name>. <what it means in practice>. Strongest case: <the best argument, as its advocate would
   put it>. Against: <the strongest objection>. Undo: <what it takes to reverse, and when that gets
   harder>.
B. ...
(C. ...)

What the agents found. <Did Claude and Codex agree independently, where they disagreed, what
neither could settle, and why it reaches you (which rule).>

Sources: <record path, clauses with paths>.
```

Rules for the writer: the brief **must** be readable with no other document open; **must** give each
option its strongest case in the words of its best advocate; **must** state the cost to undo of each;
**should** stay under 400 words; **must not** contain an internal id in the prose; **must** say what
happens if the human does not answer (the open option being built, the deadline that matters).

### 5.2 Worked example (cross-axis conflict; constructed for illustration, not an open question)

> **Should the networking part of watane be allowed to keep a short-lived copy of search results?**
> Recommendation: A, allow it narrowly (fastest searches, smallest change). If you do nothing: the
> current build answers each search by asking again over the network; nothing breaks, searches on a
> laptop stay about as slow as today.
>
> **Context.** watane lets people share and install mods without a central server. A person's
> machines sync with each other directly. A "light" machine (a laptop) does not keep everything; it
> asks one of the person's "full" machines (an always-on computer) when it searches. Two parts are
> involved: the networking part, which only moves data between machines, and the distribution part,
> which stores and verifies everything a person follows. The project's technical plan says a light
> machine should answer a repeated search from a local copy kept for a day.
>
> **The conflict.** The networking part's own vision says it must never store channels: storage
> belongs to the distribution part, so that one part alone decides what is kept and verified (this
> protects the project goal "safe by default"). The project's technical plan, which ranks above the
> part's documents but below visions, wants the copy for speed. One of them has to give.
>
> **Options.**
> A. *Amend the networking part's vision*: it may keep a copy of search answers for at most a day,
> only of data already verified, never as a source for installs. Strongest case: search results are
> answers to the networking part's own questions, not channels; keeping them where they arrive is
> simple and fast, and the limits keep the boundary's purpose intact. Against: a boundary with an
> exception invites the next exception. Undo: delete the copy and the clause; easy until other parts
> rely on it.
> B. *Keep the vision; the distribution part keeps the copy*, and the networking part asks it first.
> Strongest case: no vision changes; one part keeps owning all storage, as designed. Against: every
> search now crosses between two parts and changes the interface between them; more code for the
> same result. Undo: moderate, an interface change between two parts.
> C. *Drop the copy from the technical plan.* Strongest case: no change to any rule; searches already
> work. Against: repeated searches on a laptop stay slow, which the plan meant to fix.
> Undo: trivial.
>
> **What the agents found.** Claude chose B and Codex chose A independently. After one exchange both
> chose A: Claude moved on the argument that search answers are not channels. Both agree C costs speed
> for nothing. It reaches you because A changes a vision, which only you may do.
>
> Sources: `factory/decisions/D017-search-copy.md`; `net/VISION.md` "Boundaries"; `spec/TECHNICAL.md`
> (the search-copy clause).

## 6. Where this ladder will fail, and the guards

1. **Agents never feel unsure.** Overconfidence is the measured default, so a ladder entered by
   feeling would stay on rung 1. Guard: entry is by Door, Fit and Kind, which a reviewer can check.
   The review team **should** check each rung 1 line in its slice ("does the cited clause say that?
   is Door really none?"); a misclassified decision is a finding.
2. **Fit searches that find nothing because they did not look.** Guard: the cited clause is
   mandatory, and "no clause against" requires a search per level; a reviewer finding a missed clause
   is a finding, and three such findings become a spec or skill fix.
3. **Deliberation theatre.** Straw options, a steelman that is weak on purpose, an agreement that
   is really deference. Guards: options from both blind positions; steelman written by the side that
   did not choose the option; a changed position must cite its cause; at least one con on the chosen
   option or the record is incomplete. The human's vetoes of rung 2 conclusions are the real measure:
   track them in the front matter.
4. **Shared bias.** Claude and Codex share training data and err together, more so as they improve.
   Guards: facts go to probes, not votes; class H never stops at agreement; blind disagreement that
   ends without new evidence escalates. Residual risk: both miss the same consideration. Only the
   human's veto and later outcomes catch that; the record makes it visible.
5. **Costly loops.** Guards: 3 Codex calls per issue, 2 rounds, 2 deliberations per slice before a
   re-sketch, and the open option is always being built, so deliberation never blocks.
6. **Over-escalation.** A timid agent sends every Door `C` decision up. Guard: rung 3 must name the
   rule that sent it there; the weekly rate check; a brief without a recommendation is returned.
7. **The steward is a party.** The deputy frames the question and writes the record. Guards: Codex's
   text verbatim, Codex checks the framing in its blind step, and the record shows both blind positions.
8. **Records pile up unread.** Guard: the front matter is small and greppable; pattern scanning is tied
   to the handover, which already happens every three merges.
9. **Evidence is thin where it matters.** Almost all debate research uses questions with known
   answers, not design trade-offs. The protocol therefore leans on structure (blind positions, cited
   clauses, a mechanical stopping rule) rather than on debate's claimed accuracy gains, and should be
   revisited after about 20 records.
