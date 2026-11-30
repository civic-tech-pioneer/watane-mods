# Consistency across the documents, and conversational maintenance

Research report, part 20, written 2026-11-23. This part covers how the VISION / FUNCTIONAL / TECHNICAL
set, flat or in a hierarchy, stays coherent while the human changes it by talking to an agent.
What goes in each document belongs to the docs-content report; the obligation words belong to the
obligation-language report. Here I write rules with MUST / SHOULD / MAY as placeholders for that
vocabulary.

## 0. What the sources say, in short

- **Traceability fails on maintenance cost, not on concept.** Gotel and Finkelstein traced most
  traceability problems to *pre-requirements* traceability: where a requirement came from (who
  said it, why), more than how it links down to code
  ([Gotel & Finkelstein 1994](https://discovery.ucl.ac.uk/749/)). Later work agrees that links are
  skipped because creating and maintaining them in an evolving system costs too much
  ([Guo, Steghöfer, Vogelsang, Cleland-Huang 2024](https://arxiv.org/html/2405.10845v1);
  [Ruiz et al. 2023](https://digitalcollection.zhaw.ch/bitstream/11475/30590/1/2023_Ruiz-etal_Why-dont-we-trace_RequirementsEngineering.pdf)).
  Links decay when requirements change and the links do not
  ([automotive LLM study 2025](https://arxiv.org/pdf/2504.15427v1)).
  ISO/IEC/IEEE 29148 makes "traceable" a required property of each requirement and "consistent" a
  property of the whole set (§5.2.5 and §5.2.6,
  [2018 sample](https://cdn.standards.iteh.ai/samples/72089/62bb2ea1ef8b4f33a80d984f826267c1/ISO-IEC-IEEE-29148-2018.pdf)).
  I could not read the standard's full text, so I cite only its structure.
- **LLMs can recover links but are not reliable enough to be the only record.** The best LLMs
  reach about F1 0.8 on trace-link recovery ([2025](https://arxiv.org/html/2506.16440v1)). That
  makes them useful for *checking* links that exist, and too weak to *be* the link store.
- **Refinement gives the right informal rule.** In Event-B, each refinement adds detail. A concrete
  guard MUST be at least as strong as the abstract one, and a gluing invariant relates the
  concrete level to the abstract one
  ([Rodin handbook](https://www3.hhu.de/stups/handbook/rodin/current/html/tut_refinement.html)).
  Jackson and Zave derive a specification from requirements in steps. Each step leaves a trail of
  domain assumptions, and K, S ⊢ R must hold: domain knowledge plus specification entail the
  requirement ([Jackson & Zave 1995](https://www.cis.upenn.edu/group/verinet/references/JZ95.pdf)).
  Informally, a lower document may narrow the room the higher one leaves. It may not contradict the
  higher document or widen it, and every step down rests on a stated reason.
- **One language per bounded context.** Evans's ubiquitous language is rigorous and shared, and
  it is scoped to a bounded context. The same word may mean different things in different
  contexts ([Fowler, BoundedContext](https://martinfowler.com/bliki/BoundedContext.html)). For us,
  each subsystem is a candidate bounded context, and the project glossary is the shared kernel.
- **Docs-as-code practice:** Vale handles terms with a vocabulary of accepted terms and a reject
  list. Its agent guidance says to add a term to the vocabulary instead of silencing the rule
  ([vale.sh/AGENTS.md](https://vale.sh/AGENTS.md); [Fern guide](https://buildwithfern.com/post/automate-style-checks-vale)).
  ADRs are never edited into a new meaning. They are marked *superseded* with a link to the
  replacement ([Fowler, ADR](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html);
  [GDS](https://gds-way.digital.cabinet-office.gov.uk/standards/architecture-decisions.html)).
- **Spec-driven agent tools.** spec-kit's `/analyze` is *strictly read-only*. It runs six
  detection passes (duplication, ambiguity, underspecification, constitution alignment, coverage
  gaps, inconsistency including terminology drift) with four severities, caps output at 50
  findings, and treats any conflict with the constitution as CRITICAL, to be fixed in the lower
  artifact and never by reinterpreting the principle
  ([analyze.md](https://raw.githubusercontent.com/github/spec-kit/main/templates/commands/analyze.md)).
  Its `/constitution` command writes a "Sync Impact Report" at the top of the file: the version
  bump, changed principles, and artifacts still to update. Upstream recently *stopped*
  propagating changes into templates automatically
  ([upgrade guide](https://github.github.com/spec-kit/upgrade.html)). Kiro keeps
  requirements/design/tasks per feature plus steering files, and keeps them in sync by hand
  ([kiro.dev/docs/specs](https://kiro.dev/docs/specs/)). Tessl sells specs as the source of
  truth plus a registry. I found no published mechanism from Tessl for cross-level consistency.
  The evidence is thin here: none of these tools checks *vertical* consistency
  (vision → functional → technical) the way the human wants. spec-kit comes closest, with its
  constitution as the top level.
- **LLMs as contradiction detectors are uneven.** On ContraDoc, GPT-4 was best and sometimes beat
  humans, but it was still unreliable on contradictions that need nuance
  ([Li et al., NAACL 2024](https://aclanthology.org/2024.naacl-long.362)). Pairwise NLI on
  requirements works well without domain training
  ([automotive NLI](https://www.se-rwth.de/publications/Natural-Language-Inference-for-Consistency-Checking-in-Requirements-Engineering-Evaluating-LLMs-on-Semisynthetic-Automotive-Data.pdf)),
  and hybrid methods (LLM plus rules or similarity clustering) beat a pure LLM
  ([arXiv 2412.01657](https://arxiv.org/html/2412.01657v1);
  [RE 2025](https://conf.researchr.org/details/RE-2025/RE-2025-re-next--papers/19/Combining-Established-and-Emerging-Techniques-to-Detect-Inconsistencies-in-Requireme)).
  Long contexts lose the middle ([Liu et al. 2023](https://arxiv.org/abs/2307.03172)). LLM judges
  show position bias and flip on identical prompts
  ([Zheng et al.](https://arxiv.org/pdf/2306.05685); [Shi et al.](https://arxiv.org/abs/2406.07791);
  [2408.13006](https://arxiv.org/html/2408.13006v2)). **Consequence:** judgment checks MUST be
  small and pairwise, MUST cite evidence that a script can verify, and MUST NOT run as "read all
  six documents and find problems".

What watane already does right: vision goals carry ids (V1 to V6), functional requirements carry
ids (`F-MAKE-1`), and each functional area names the vision step it serves. A subsystem vision has
a "Goals served" table that maps to project V-ids, and a "Boundaries: what `net` must never
become" list. TECHNICAL has a "Not designed yet" section, and source files cite their TECHNICAL
section (`//!`, checked by `check.sh`). The flaws: TECHNICAL cites F-ids only rarely (6 times in
`spec/TECHNICAL.md`, once in `net/TECHNICAL.md`), so downward coverage cannot be checked. Glossaries
exist per document but nothing checks them against each other. Records (`REVIEW.md`,
`ARCHITECTURE-PROPOSAL.md`) sit beside contracts at 2 to 4 times their size.

## 1. "Unsurprising given the higher document, and strictly more"

Let H be the higher document and L the one below it: VISION → FUNCTIONAL, FUNCTIONAL → TECHNICAL,
and in a hierarchy, project X → subsystem X. A subsystem's VISION sits below the project's VISION
*and* above its own FUNCTIONAL.

**An item** is the unit the check works on: in VISION a goal, a boundary or a success criterion;
in FUNCTIONAL a requirement, a term or a scenario; in TECHNICAL a numbered section, an interface
or a format.

**Definition.** L is *consistent with* H when four conditions hold:

1. **Grounded (unsurprising).** Every item of L has a parent in H: an item of H that it serves,
   cited explicitly or through its section. A reader of H who meets the L item can say why it is
   there.
2. **Covered (strictly more).** Every item of H that is in L's scope has at least one child in L,
   or appears in L's deferral list ("Not designed yet" / "Later"). A goal the functional spec never
   serves, or a requirement no technical section realises, is a gap, not a style issue.
3. **Refining, never contradicting.** No item of L permits what its parent forbids, forbids what
   its parent requires, or uses a weaker obligation than its parent (Event-B's guard
   strengthening, read informally). L MAY narrow: it may pick one of the options H leaves open, or
   add a constraint H is silent on. L MUST NOT widen.
4. **Same words.** Every term L uses that H defines carries H's meaning. A term L introduces is in
   L's terms table, or in the nearest higher table when a sibling also uses it.

**What counts as a new concept.** A new concept is a noun phrase in L's diff that names a thing
the system has or does, and that is not in the union of the glossaries at L's level and above. It
is one of:
- a new **actor or role** (a judge, a light machine);
- a new **object or state** the system keeps or a person sees (a toolset, an agent session);
- a new **capability**, something a person can now do;
- a new **party or dependency**, something outside the system that it relies on;
- a new **limit or guarantee** with its own name (a byte limit, a class of machine);
- in TECHNICAL only: a new **interface, format on disk or on the wire, or boundary**.

The following are *not* new concepts. A synonym of an existing term is a drift finding instead. So
are a part or step of an existing concept, an adjective on one, and an implementation means that
only realises a parent (a library, an algorithm, a data structure that crosses no boundary).

**The human's example as rules** (for FUNCTIONAL; the same shape holds one level down):

- **C1.** A new concept in FUNCTIONAL MUST have a parent in VISION that motivates it. The parent
  need not name the concept: "V4 No center" motivates "index" without saying "index". If no parent
  exists, the change MUST carry a proposed VISION sentence that gives the motivation, or the
  concept MUST be dropped.
- **C2.** A new concept in FUNCTIONAL MUST either have a realising section in TECHNICAL, or be
  listed in TECHNICAL's deferral list with its id. The maintaining agent MUST NOT invent the
  design. How is the foreman's (deputy, "Why and what are yours"), so the deferral entry is the
  normal outcome of a conversational change.
- **C3.** A new concept in TECHNICAL that a person or another subsystem can see (an interface, a
  format, a boundary) MUST have a parent requirement in FUNCTIONAL. A means that no one outside
  sees needs only its parent section's citation.
- **C4.** A new concept in a subsystem MUST fall inside that subsystem's VISION responsibilities,
  and MUST NOT be on its "never" list. If it fits no subsystem's responsibilities, it is a
  placement question (a new subsystem, or a widened one) and goes up the decision ladder.

**How an agent detects a new concept.** The mechanical part comes first, then judgment:
(a) a script lists the terms each glossary defines, plus bold or `code` noun phrases and new
table rows in the diff, minus the known terms. That gives a candidate list with high recall and
many false positives.
(b) An LLM classifies each candidate, one call per candidate with only the sentence and the
glossary entries nearby: *new concept / synonym of X / part of X / means*.
(c) For each real new concept, an LLM looks for a parent in H. The input is the item and H's list
of item ids with their one-line titles, not the whole of H. It MUST return the parent's id and a
verbatim quote, or "none".

## 2. The link mechanism

**Options.**
(A) Every statement carries an id and a parent id: the DOORS style.
(B) Glossary only: concepts are anchored in terms, and links are inferred.
(C) Section-level links: ids on items that are referenced, and "serves" citations per section.

(A) is the most reliable for agents and the most expensive. Every sentence churns ids, literal
agents get noisy prose, and the literature shows this is exactly the cost that kills traceability
in practice. (B) is cheap, but it leaves every link to an LLM's recall (about F1 0.8), which fails
a contract system: a missed link is a silent gap. (C) gives agents an explicit, greppable backbone
at the granularity where the decisions live, and leaves the fine-grained "does this sentence fit"
question to a judgment check that verifies the backbone instead of replacing it.

**Recommendation: (C) plus the glossary, concretely:**

- **L1.** VISION goals and boundaries MUST carry ids: `V1`… for goals, `VB1`… for boundaries
  ("never" items). Success criteria MAY carry ids.
- **L2.** Every FUNCTIONAL requirement MUST carry an id `F-<AREA>-<n>`. Every FUNCTIONAL area
  heading MUST cite the vision ids it serves: `### 2.3 Install (serves V5, V6)`. A requirement
  whose parent differs from its area's MUST cite it inline: `(V3)`.
- **L3.** Every TECHNICAL section that realises requirements MUST carry a `Realises:` line listing
  F-ids or whole areas (`F-RUN-*`). A section that serves no requirement (constraints, build
  order) MUST say `Realises: –` and cite the section or goal that motivates it.
- **L4.** Ids MUST never be reused. A removed item's id is retired; the record says so. Ids MUST
  NOT be renumbered to close gaps.
- **L5.** Each document level has one terms table. A term MUST be defined in exactly one table:
  the highest level that uses it. Lower documents MUST use it unchanged, and MAY add a narrower
  term that cites it.
- **L6.** Code cites TECHNICAL sections (watane's `//!` rule), not F-ids. Tests that prove a
  requirement SHOULD name its F-id in the test name or doc comment. This is the only code-level
  link worth its cost, because it makes "requirement with no test" checkable.

**Hierarchy.** Ids are prefixed with the subsystem when it has its own three documents:
`net:F-SYNC-3`, `net:VB2`. A subsystem's VISION "Goals served" table MUST map each local goal to
one or more project V-ids (watane already does this). A subsystem FUNCTIONAL area MAY cite a
project F-id when it realises a project-level requirement (`serves F-SHARE-2, net:V1`). The
project TECHNICAL's subsystem list (watane §2) MUST name each subsystem, and every
cross-subsystem interface MUST be defined in exactly one TECHNICAL: the one its subsystem's
vision says owns it. **Flat:** the same rules, with no prefix and no "Goals served" table. A
project becomes hierarchical by adding prefixes to the new subsystem's ids only. Project ids keep
their names, so no link breaks.

**Where the map lives.** `factory/config.toml` already lists `spec` in priority order. Add the
subsystems so both skills and the checker read one source:
`[spec] levels = ["spec/VISION.md", "spec/FUNCTIONAL.md", "spec/TECHNICAL.md"]` and
`subsystems = ["net", "log", ...]` (each with `<sub>/VISION.md` and its siblings). Without
`subsystems` the project is flat.

## 3. The change protocol

**Critique of the original two-pass idea.** Extraction and then integration is right. Separating
"what did the human decide" from "where does it go" is the
[Gotel & Finkelstein](https://discovery.ucl.ac.uk/749/) point: the origin of a requirement is
what gets lost. I see five gaps in the original:
(1) it assumes every utterance is a statement. Musings, questions and examples are not, and a
literal agent will turn "maybe we could…" into a SHOULD.
(2) "Never strengthen" is only half of it. An agent also MUST NOT *weaken* silently, for example
by turning the human's "always" into a SHOULD for safety.
(3) It does not say how to find the *other* documents a statement touches. That is impact
analysis, and it needs the links of section 2.
(4) Propagation is asymmetric. An upward edit (into VISION) changes the human's own document. A
downward edit (into TECHNICAL) would invent design the foreman owns. Neither should be written
freely.
(5) Keeping the quote inside the contract bloats it and makes literal agents read the quote as a
rule.

**Refined protocol, as it would read in the skill:**

1. **Classify each utterance.** Each part of the human's message MUST be classed as *decision*
   (they state what is or must be), *preference* (they lean, with a qualifier), *question*,
   *example* or *thinking aloud*. Only decisions and preferences become candidate statements.
   When the class is unclear, the agent MUST ask, and MUST NOT guess upward.
2. **Extract candidates.** For each candidate, record: the statement in the project's words; the
   obligation, taken from the human's own word (always/never → MUST, usually → SHOULD, could →
   MAY; the obligation-language report owns this mapping); the certainty (*said*, or *inferred*
   from context); the human's verbatim quote; the target level, by the *why/what/how test*
   (a reason or a boundary → VISION, behaviour a person sees → FUNCTIONAL, a means → TECHNICAL);
   and the target scope (project or subsystem, by the subsystems' VISION responsibilities and
   never-lists).
3. **Find the impact set.** For each candidate:
   (a) by id: the parent and children of the item it changes (grep the links);
   (b) by term: every use of each term it introduces, renames or redefines, in every document at
   every level;
   (c) by judgment: an LLM given the candidate and the *titles* of the items in each sibling
   document returns the ids that may conflict.
   The union is the set to read in full. Items outside it MUST NOT be edited.
4. **Draft the change set.** One coherent change across all files in the impact set:
   - the edits the human's words justify, at the obligation they said;
   - **upward:** if C1 fails, a *proposed* VISION sentence, marked as proposed. It MUST NOT be
     merged without the human's yes (AGENTS.md: going against or changing a vision is the
     human's);
   - **downward:** if C2 fails, a deferral entry in TECHNICAL ("`F-X-4`: not designed yet; the
     foreman designs it in the slice that builds it"). It MUST NOT contain a design;
   - **follow-on:** wording fixes forced by a term change (renames everywhere) MAY be applied
     without asking, because they change no meaning;
   - **conflicts:** an existing statement the candidate contradicts MUST NOT be silently
     replaced. List it as "replaces `F-X-2`" so the human sees what goes.
5. **Never change meaning on your own.** The agent MUST NOT raise or lower an obligation beyond
   the human's word. It MUST NOT widen scope ("for pages" stays "for pages"). It MUST NOT merge
   two statements into one rule unless the human said both. An inferred candidate MUST be shown
   as inferred.
6. **Check.** Run the checker (section 4) on the change set before showing it. Findings it
   introduces MUST be fixed or shown.
7. **Show the human.** First a statement table: one row per statement with id, document, old →
   new, obligation, said/inferred, and the quote. Then the proposed upward edits as questions
   (one decision each, per the decision ladder). Then the diff by path, which is the source of
   truth for review. While the human is at the keyboard, the change set MUST be shown before it
   is committed. When they are away (a deputy deciding a foreman's question), a change that only
   records a decision the deputy is allowed to make MAY be committed and listed under
   `Deputy decisions`.
8. **Commit and record.** One commit per change set, by path. It goes on `main` only when no
   slice in flight touches those files (README, "One writer on main"); otherwise it goes through a
   PR. Append one entry to the record (below).

**Where the quote lives.** Not in the contracts. Keep a record next to them, `spec/LOG.md` (one
per level that has documents; for a subsystem, `<sub>/LOG.md`). It is append-only and newest
first. Each entry holds the date; the human's verbatim words; the statements made, by id, with
their obligation; ids retired or replaced ("`F-X-2` superseded by `F-X-7`", ADR style); and the
proposed upward edits with their answer. This keeps contracts current-state and short, and makes
pre-requirements traceability a grep (`grep F-X-7 spec/LOG.md`). It also follows AGENTS.md's
contract/record split. The commit message carries the same quote as a second copy. Agents MUST
NOT cite LOG.md as a rule, and SHOULD read it only to answer "why is this here".

## 4. The consistency check

Run it **on the diff** after every change set and before the deputy sketches a slice (cheap,
scoped to the impact set). Run it **in full** on demand, after a hierarchy change, and when a
slice reports a spec conflict. It is read-only and outputs findings. It never fixes anything
itself, as with spec-kit `/analyze`.

**Mechanical checks** (a script, `spec-lint`, which runs in seconds and goes in each project's
gate and CI):

| # | Check |
|---|---|
| M1 | ids are unique per scope and well formed; no retired id (from LOG.md) reappears |
| M2 | every cited id (`serves`, `Realises`, inline, Goals served, `//!` sections) resolves |
| M3 | every FUNCTIONAL area cites ≥1 V-id; every TECHNICAL section has a `Realises:` line (C1/C3 at section grain) |
| M4 | every F-id is realised by a TECHNICAL section or listed in its deferral list (C2) |
| M5 | every V-id is served by ≥1 F area, or marked later (coverage) |
| M6 | every subsystem goal maps to a project V-id; every subsystem in `config.toml` has its three files |
| M7 | each term is defined in exactly one table; no term in a reject list (synonyms recorded as `X: use Y`, as Vale does) |
| M8 | obligation words only from the vocabulary; no TODO/TBD outside an open-points section |
| M9 | file links and section references resolve; the docs' `config.toml` `spec` list matches the files |
| M10 | candidate new terms in the diff (noun phrases not in any glossary), as input for J1 |

**Judgment checks** (LLM; each one is pairwise and small):

| # | Check | Input |
|---|---|---|
| J1 | Is each M10 candidate a new concept, a synonym, a part, or a means? | the sentence plus nearby glossary rows |
| J2 | Does the cited parent motivate the child? (grounding is real, not just cited) | child item plus parent item |
| J3 | Does the child contradict or weaken the parent? (refinement) | the same pair |
| J4 | Does a new item conflict with a sibling at the same level? | the item plus the sibling items in its impact set |
| J5 | Does a subsystem item fall inside its VISION responsibilities and outside its never-list? (C4) | the item plus the subsystem vision |
| J6 | Is a term used with a meaning different from its definition? | the uses plus the definition |
| J7 | Cross-axis tension: does the item agree with one axis (e.g. project TECHNICAL) and clash with another (subsystem VISION)? | the item plus both parents |

**Keeping the judgment checks reliable:**

- **R1.** Each call MUST see only the pair or small set named above, never whole documents. This
  avoids the lost-in-the-middle effect and ContraDoc's weakness with long documents.
- **R2.** Each finding MUST quote both spans verbatim and give their ids. The script MUST drop any
  finding whose quotes are not found in the files. This removes hallucinated findings for free.
- **R3.** The verdict comes from a fixed set (`ok / conflict / weaker / unmotivated / unclear`)
  with a one-line reason. Free prose is not a verdict.
- **R4.** Findings at high severity (J3, J5 and J7 on a guard item, anything touching a security
  boundary) MUST be confirmed by a second, independent judge from the other vendor (Codex), with
  the pair order swapped. Only findings that both judges keep count as CRITICAL or HIGH. A split
  verdict is shown as *unsure*.
- **R5.** Accepted tensions go into an allowlist file, `spec/ACCEPTED.md`: the finding's ids, the
  reason, the date. The checker then skips that pair until either item changes. This follows the
  human's rule "accepted risks: log, do not report".
- **R6.** Calibrate once per skill change. Seed a copy of a real spec set with about 20 known
  defects (a contradiction, a weakened MUST, an unmotivated concept, a synonym) and about 20
  benign changes, then measure recall and false positives. Keep the fixture beside the skill and
  re-run it whenever the prompt changes. This is mutation testing for the checker.
- **R7.** Severity follows spec-kit's scale. A conflict with a VISION boundary or a security
  boundary is CRITICAL, and it is fixed in the lower document or taken to the human, never
  resolved by rereading the vision. Output is capped at about 30 findings, worst first.

A J7 finding is never auto-resolved: it goes to the decision ladder (agent decides when low risk
and reversible; Claude and Codex deliberate otherwise; the human gets a self-contained question
when they cannot agree).

## 5. Skills

**Do not make one skill per document.** Triggers would overlap ("the human said something about
sync": vision or functional?), and the consistency rules would be repeated three times. Split by
*act* instead, and keep the per-document quality criteria from the docs-content report as
reference files the skills load when they need them.

| Skill | Trigger | Owns | Writes |
|---|---|---|---|
| `spec-change` | the human states a decision or preference about why, what or how (in any session, the deputy's included); "/spec"; a foreman's question the deputy answers with a fact the spec lacks | section 3: classify, extract, impact set, one change set, the statement table, commit, LOG.md | contracts (current level and below), LOG.md; upward edits only as proposals |
| `spec-check` | "/spec-check"; called by `spec-change` before it shows a change; by the deputy before it sketches; on demand, in full | section 4: runs `spec-lint`, then J1 to J7, and reports findings | nothing but its report (and ACCEPTED.md, only when the human accepts) |
| `spec-adopt` | once per project, or when a flat project gains subsystems | assigns missing ids, adds `serves` and `Realises` lines, merges glossaries, creates LOG.md, writes `[spec]` in config.toml; the result is one reviewable PR | all the docs, once |

Shared files: `references/{vision,functional,technical}.md` (criteria from the docs-content
report), `references/obligations.md` (from the obligation-language report), and
`references/links.md` (section 2 of this report). The checker script, `scripts/spec-lint`, is
plain shell and awk like `check.sh`, so it runs in a cloud clone without plugins.

**Fit with the deputy.**
- The skills live in `watane-mods/factory/skills/`. `spec-change` and `spec-check` are linked into
  `~/.claude/skills` like the deputy. `sync.sh` also copies `spec-check` and `spec-lint` into each
  project's `.claude/`, because a cloud foreman loads no plugins and MUST be able to run the
  mechanical check in its gate.
- Deputy section 5, "the build team edits the spec that owns the fact", becomes "…edits it by the
  `spec-change` protocol, steps 2 to 6, with no human step; a VISION edit is only proposed, and goes
  under `Waiting on the human`."
- Deputy section 2: before sketching, run `spec-check` on the specs changed since the last
  sketch. A CRITICAL finding comes before any new slice, as a spec fix.
- A slice that fills a TECHNICAL deferral entry removes it in the same PR. `spec-lint` M4 then
  proves that every requirement is either designed or listed as not designed yet. The reviewer's
  validator SHOULD run `spec-lint` too.
- The router (decomposer) above projects only hands a project its part. The project's agent then
  applies `spec-change` within that project. A statement that spans two projects becomes one
  change set per project, with the shared interface written the same in both, mirroring
  "Slices that span projects".

**What will not work, said plainly.** An LLM reading all the documents and declaring them
consistent: the evidence does not support it, and a "pass" would be trusted wrongly. Per-sentence
ids: agents would follow them, humans would stop maintaining them. Auto-propagating into VISION or
into a technical design: the first takes the human's document from them, and the second takes the
foreman's job. Quotes inside contracts: literal agents would treat a chatty quote as a rule.

---

**Summary of recommendations (10 lines)**
1. Consistent = grounded (every lower item has a parent above), covered (every higher item has a child or a deferral entry), refining (narrows, never contradicts or weakens), same words.
2. A new concept = a new actor, object, capability, party, named limit, or (technical) interface/format/boundary that is in no glossary at its level or above; synonyms, parts and means are not concepts.
3. Rules C1 to C4: a new FUNCTIONAL concept needs a VISION parent (proposed upward if missing), plus a TECHNICAL realisation or deferral entry; it never gets an invented design.
4. Links: ids on vision goals/boundaries and functional requirements, `serves` per functional area, `Realises:` per technical section, one terms table per level; no per-sentence ids.
5. Hierarchy: prefix subsystem ids (`net:F-SYNC-3`), map "Goals served" to project V-ids, and declare subsystems in config.toml `[spec]`; flat projects omit both.
6. Change protocol: classify the utterance, extract with the human's obligation word, compute the impact set by id + term + judgment, draft one change set, never strengthen or weaken, show a statement table then the diff.
7. Upward (vision) edits are always proposals for the human; downward gaps become "not designed yet" entries for the foreman.
8. Quotes go to an append-only `spec/LOG.md` (plus the commit message), never into contracts; replaced ids are marked superseded there.
9. Checker: `spec-lint` script (M1 to M10, in every gate and CI) plus small pairwise LLM checks (J1 to J7) with verified quotes, a cross-vendor second judge for severe findings, an accepted-tensions allowlist and a seeded calibration fixture.
10. Three skills, `spec-change`, `spec-check` and `spec-adopt`, with per-document criteria as shared references; the deputy calls them; cloud foremen get `spec-lint` through sync.
