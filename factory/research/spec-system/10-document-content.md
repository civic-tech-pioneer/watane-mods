# 10. What belongs in each document

Researcher: document content. Scope: what VISION, FUNCTIONAL and TECHNICAL must, should and may
contain, at project and at subsystem level, and what they must not contain. Obligation words are
used deliberately (**must** = a check fails without it; **should** = the default, a deviation is
recorded with a reason; **may** = allowed, no reason needed). The obligation vocabulary itself is
another researcher's part; cross-document upkeep over time is another's (handoffs in section 8).

## 0. Recommendation in one paragraph

Give every fact one home, chosen by what would make it false. A VISION fact stays true when the
product is redesigned; a FUNCTIONAL fact stays true when the product is rebuilt on other
technology; a TECHNICAL fact stays true when the code is refactored inside one part; anything that
a refactor inside one part can change lives in code. Facts about *when* or *how it went* (stages
built, questions answered, slice ids, dates) are records and never live in a contract. A subsystem
VISION is a responsibility charter: a one-line mission, a closed list of responsibilities, its
secrets, and "never" lines that each name who owns the thing instead. With that, placing new work
is a mechanical walk over the charters (section 4).

## 1. What the sources contribute (and what does not transfer)

- **ISO/IEC/IEEE 29148:2018** separates stakeholder requirements (StRS: purpose, stakeholders,
  needs), system requirements (SyRS: context, functions, user characteristics) and software
  requirements (SRS), and allows the first two to merge on small projects
  ([ISO preview](https://standards.iteh.ai/catalog/standards/iso/8cf2bc2b-8b5e-4907-a82a-d1c5676c9e85/iso-iec-ieee-29148-2018),
  [SWEBOK summary](https://sites.google.com/site/profvanselow/swebok/software-requirements-ch-1/5-specification/syrs)).
  Maps cleanly: VISION ≈ StRS, FUNCTIONAL ≈ SyRS, TECHNICAL ≈ design. Evidence thin: I read
  outlines, not the paid normative text.
- **Volere** puts purpose, stakeholders, mandated constraints and naming conventions before any
  requirement, and gives each requirement a fit criterion
  ([template](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)). Transfers: a terms table in
  FUNCTIONAL, and "each requirement is checkable". Does not transfer: its 27 sections; agents pad
  empty sections.
- **Product vision practice.** Pichler's vision board: vision, target group, needs, product, business
  goals ([board](https://www.romanpichler.com/tools/the-product-vision-board/)). Moore's positioning
  statement (for / who / the product is / that / unlike / our product) forces a "who" and an
  "unlike". Amazon's working-backwards PR-FAQ forces the customer problem in the customer's words
  ([Bryar & Carr, *Working Backwards*](https://www.workingbackwards.com/concepts/working-backwards-pr-faq-process)).
  Critique: a PR-FAQ is a pitch frozen at one date; it is a good one-off for a new project's first
  vision draft, not a maintained contract. Non-goals: the Google design-doc habit of an explicit
  "non-goals" list ([Ubl, design docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/))
  is the single most useful thing for literal readers: it stops scope creep that a goal list
  never forbids.
- **EARS** (Mavin): five templates, ubiquitous / When / While / If-then / Where
  ([Mavin](https://alistairmavin.com/ears/)). Ideal for agents: each requirement has one trigger,
  one system, one response, so it is testable and diffable. **Gherkin/BDD** is good for scenarios
  but duplicates the tests if written in the spec; keep scenarios as a short table that points at
  the requirements they test. **Use cases** (Cockburn's user-goal level) and **story mapping**
  (Patton: activities as a backbone, releases as horizontal slices,
  [Patton](https://jpattonassociates.com/the-new-backlog/)) give journeys and the order of work.
- **arc42** (12 sections: goals, constraints, context, strategy, building blocks, runtime,
  deployment, crosscutting, decisions, quality, risks, glossary; [arc42](https://docs.arc42.org/home/))
  and **C4** (context, container, component, code; [c4model.com](https://c4model.com/)) shape
  TECHNICAL. C4's own advice that the code level is rarely worth documenting supports "code facts
  live in code". **ADRs** (Nygard: context, decision, status, consequences,
  [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); MADR adds
  drivers, options, pros and cons, confirmation, [MADR](https://adr.github.io/madr/)): the
  *current* rule belongs in TECHNICAL; the deliberation is a record.
- **Parnas.** Each module hides one design decision likely to change, its secret; a module guide
  lets a reader find the one module that owns a concern without reading the others
  ([Parnas, Clements, Weiss 1985](https://john.cs.olemiss.edu/~hcc/csci555/notes/localcopy/Parnas_Modular_Structure.pdf)).
  This is the placement test's backbone.
- **Responsibility-driven design** (Wirfs-Brock & McKean, *Object Design*, 2002): a role has
  responsibilities (to know, to do, to decide) and collaborators; role stereotypes (information
  holder, structurer, service provider, coordinator, controller, interfacer) name a part's
  character in one word ([overview](https://www.wirfs-brock.com/PDFs/A_Brief-Tour-of-RDD.pdf);
  evidence: the PDF did not parse, stereotype list from the book).
- **DDD bounded contexts and context maps** (Evans; [Fowler](https://martinfowler.com/bliki/BoundedContext.html)):
  each part owns its language; the map names the relation between parts (upstream/downstream,
  published language, anticorruption layer). **Team Topologies** frames a part's offer as an
  interface others consume "as a service" ([teamtopologies.com](https://teamtopologies.com/key-concepts)).
  Both support: a subsystem has its own terms, and its offer is stated from the consumer's side.
- **Spec-driven tools for agents.** spec-kit: a `constitution.md` of principles, `spec.md` that
  must focus on "WHAT users need and WHY" with `[NEEDS CLARIFICATION]` markers instead of guesses,
  `plan.md` for technical choices, plus `data-model.md`, `contracts/`, `research.md`, `tasks.md`
  ([spec-driven.md](https://github.com/github/spec-kit/blob/main/spec-driven.md)). Kiro: steering
  files `product.md` / `tech.md` / `structure.md`, and per feature `requirements.md` (user stories,
  acceptance criteria) / `design.md` / `tasks.md` ([Kiro specs](https://kiro.dev/docs/specs/),
  [steering](https://kiro.dev/docs/steering/)). Tessl "spec-as-source": each requirement carries a
  `Verified by: [@test]` line and the spec declares the files it owns
  ([Tessl rule](https://tessl.io/registry/spec-driven-development/spec-as-source/4.0.0/files/rules/spec-as-source.md)).
  BMAD: brief, PRD (functional and non-functional requirements, epics), architecture, sharded per
  section ([BMAD kb](https://app.unpkg.com/bmad-method@4.35.0/files/bmad-core/data/bmad-kb.md)).
  Böckeler's review of Kiro, spec-kit and Tessl
  ([martinfowler.com](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html))
  names exactly the failures to design against: unclear line between functional and technical,
  verbose repetitive markdown nobody reviews, and agents that over-apply a principle file.
  All these tools are feature-scoped (one spec per change); watane's scheme is *standing* documents
  for the whole product, closer to Kiro steering plus arc42. Their task files map to watane's
  `factory/tasks/`, not to the three contracts.

## 2. Mechanical tests an agent applies to every statement

These decide the home of a statement. An agent **must** apply them, in this order, before writing.

1. **Record test.** Does it say when, by whom, in which stage/slice/PR, or that something "is
   built", "was answered", "is done"? → a record (`NOTES.md`, `PLAN.md`, task brief, ADR file),
   never a contract. A contract **may** cite a record by id only in a trailing "Origin:" note.
2. **Code test.** Could a change inside one part's source alter it without any other part, any
   user or any caller noticing (private module names, file layout below the crate, helper
   functions, a pinned library patch version)? → code and its `//!` line, not TECHNICAL.
3. **Rebuild test.** Would it stay true if the product were rebuilt on different technology
   (another language, protocol, library, vendor)? No → TECHNICAL. Yes → go on.
4. **Redesign test.** Would it stay true if the product's behaviour were redesigned to reach the
   same goals in another way (other commands, other screens, other flows)? No → FUNCTIONAL.
   Yes → VISION.
5. **Observer test** (FUNCTIONAL vs TECHNICAL, for doubt in step 3): can a user, a maker or a
   calling program observe it without reading the source? Yes, and it names no technology →
   FUNCTIONAL. A visible number (a 10-minute code validity) is FUNCTIONAL; why 10 minutes is
   TECHNICAL's reason.
6. **Scope test** (project vs subsystem): does it concern more than one subsystem, or a user of
   the whole product? → project document. Only the inside or the offer of one subsystem →
   that subsystem's document. A flat project has only the project documents.

A named vendor or product the person must use (Claude, GitHub) passes the rebuild test only if
replacing it changes what the person experiences; then it **may** appear in FUNCTIONAL as a
named option, and **should not** appear in VISION, which names the need ("the participant's own
agent subscription").

## 3. The six documents

### 3.1 Project VISION

- **Purpose:** why the product exists and what it will and will not be; the yardstick for every
  lower decision. **Reader:** the human, the deputy deciding the next slice, any agent judging a
  conflict.
- **Must contain:** one-paragraph statement (who, what, unlike what); the problem and why now;
  numbered goals (stable ids, each an outcome for a named kind of person); non-goals; success
  criteria of the current horizon, each observable by a person.
- **Should contain:** order of work as a priority between goals (not a status); "later, not now".
- **May contain:** principles that trade one goal against another ("V5 beats V3 when they
  conflict"), named people or personas.
- **Must not contain:** technology, formats, component names, requirement ids, stage or slice
  ids, dates of completion, file paths, links to lower documents. A goal **must not** be a
  feature ("search by interface" is functional; "a person finds work that fits their need" is a
  goal).
- **Quality checks:** every goal passes the redesign test; every goal is served by ≥1 functional
  area (handoff: consistency); every non-goal is phrased so a requirement could violate it; no
  sentence is a "how"; under about 1200 words.
- **Failure modes:** vision as roadmap (status and stage numbers creep in); vision as feature list;
  goals so broad nothing violates them; no non-goals; later steps written in detail long before
  they are next.

### 3.2 Project FUNCTIONAL

- **Purpose:** what the product does, observable from outside, free of technology. **Reader:** the
  deputy cutting slices, the user-sim agent, the validator checking acceptance.
- **Must contain:** terms (every domain noun used in requirements, defined once); requirements
  with stable ids, grouped by goal or by order-of-work step, each one EARS-shaped, one behaviour,
  checkable; journeys (user-goal level, one per success criterion of the vision) naming the
  requirements they exercise; quality requirements that a person observes (refusals name the
  cause, works offline).
- **Should contain:** a `Serves:` goal id per group; actors and their permissions; what is
  explicitly later.
- **May contain:** user-visible numbers and limits; a named external service the person chooses
  (see section 2, last paragraph).
- **Must not contain:** subsystem or crate names, file formats, protocols, libraries, algorithms,
  API signatures, test file paths, stage ids, references into TECHNICAL. A requirement **must
  not** state how the product checks itself ("the host verifies with Ed25519").
- **Quality checks:** each requirement passes rebuild and observer tests; each has one trigger and
  one response; each traces up to a goal; each is covered by a journey or scenario; no term used
  before it is defined; no "should" inside a requirement (use "shall"; optionality is EARS
  "Where").
- **Failure modes:** solution leaking in (the profession's oldest failure, per Böckeler); one
  requirement with three behaviours joined by "and"; journeys that restate requirements; terms
  table missing, so lower documents coin synonyms.

### 3.3 Project TECHNICAL

- **Purpose:** how the product is built at the level where parts meet: constraints, the
  decomposition, what flows between parts, cross-cutting mechanisms (security model), and the
  decisions with reasons. It is Parnas's module guide plus arc42 sections 2-5, 8, 9.
  **Reader:** the foreman and implementer agents, the validator checking fit.
- **Must contain:** technical constraints (stack, platforms); the parts (one row each: name,
  reason to exist in one line, depends on, step); dependency rules (no cycle, who never does
  what); the flows between parts; the security model (assets, attackers, boundaries, what is not
  protected); decisions in force with a one-line reason each.
- **Should contain:** a context diagram (C4 level 1-2) in text; the journey test location rule;
  "not designed yet" questions with the step that needs them.
- **May contain:** shared formats owned by no single subsystem; reference material links.
- **Must not contain:** a subsystem's signatures or inner modules (they live in its TECHNICAL);
  build status; history of a decision; behaviour not already in FUNCTIONAL.
- **Quality checks:** every part's reason to exist traces to a functional area; every user-visible
  effect of a decision exists in FUNCTIONAL; every decision states its reason and, if costly, its
  undo; no signature appears here that also appears in a subsystem TECHNICAL.
- **Failure modes:** decisions table as a changelog (slice ids, "designed in S73"); decisions
  without reasons; restating subsystem detail, so two copies drift; a build-order table that turns
  into a status board.

### 3.4 Subsystem VISION (responsibility charter; section 4 has the detail)

- **Purpose:** what this part is for, what one may expect of it, what it never does. **Reader:**
  whoever must decide where work goes; the subsystem's own agents.
- **Must contain:** mission (one sentence), responsibilities, non-responsibilities (each naming the
  owner instead), goals served (project goal ids), success.
- **Should contain:** role stereotype, secrets, collaborators by role.
- **Must not contain:** technology, libraries, types, traits, file paths, section numbers of any
  TECHNICAL, requirement ids of its own FUNCTIONAL.
- **Quality checks / failures:** section 4.

### 3.5 Subsystem FUNCTIONAL

- **Purpose:** the observable behaviour of this part, from the side of its users and its callers
  (other subsystems are callers). **Reader:** the implementer and validator of this part.
- **Must contain:** terms new to this subsystem (never redefine a project term); EARS requirements
  with ids prefixed by the subsystem (`NET-F-1`) and a `Traces:` line to project requirements or
  this subsystem's charter; scenarios that each name the requirements they test.
- **Should contain:** the offer to other subsystems as behaviour ("when a caller asks what is held,
  the subsystem answers ..."), not as signatures.
- **Must not contain:** what the project FUNCTIONAL already says (cite it); behaviour outside its
  charter; types, crates, protocols, file paths, build stages.
- **Quality checks:** every requirement traces up; every responsibility in the charter has at least
  one requirement; none falls under a "never" of the charter.
- **Failure modes:** restating the project requirement in other words (drift); subsystem
  requirements that are really another subsystem's behaviour ("the app shall show ...").

### 3.6 Subsystem TECHNICAL

- **Purpose:** the one place for this part's signatures, formats, algorithms, errors, security
  properties and test plan. **Reader:** the implementer.
- **Must contain:** the public interface (signatures, only here); formats it owns, byte-exact
  where others must interoperate; behaviour per requirement (algorithm, limits, errors); security
  properties it holds; what it provides to and needs from other subsystems; test plan by
  requirement; decisions with reasons.
- **Should contain:** dependencies with the reason for each; open questions with the step that
  needs them.
- **May contain:** an outline of inner modules, when it explains a security boundary.
- **Must not contain:** build plan status, "notes (built)", answered-question narratives with test
  names and library versions as evidence, per-stage diaries. An answered question **must** be
  turned into a rule in the right section and removed; its narrative goes to a record.
- **Failure modes:** grows without bound because records accumulate (net/TECHNICAL is 10.5k
  words); duplicates the project's flows; contradicts the project TECHNICAL silently.

**Project vs subsystem, in short:** project documents speak of people and the whole product;
subsystem documents speak of one part and its callers. A subsystem document **must not** restate
a project fact; it **must** cite it by id.

## 4. Subsystem VISION as a responsibility charter

### 4.1 Where a subsystem's "why" comes from

A subsystem exists because the project TECHNICAL decided the decomposition (Parnas: decomposition
is a design decision). So the subsystem chain is project VISION → FUNCTIONAL → TECHNICAL (its row:
reason to exist) → subsystem VISION → FUNCTIONAL → TECHNICAL. Rule: a subsystem VISION's mission
**must** agree with its row in the project TECHNICAL's parts table, and **must** name the project
goals it serves. This resolves the apparent oddity of a "vision" below a technical document.

### 4.2 Sections

1. **Mission.** One sentence of the form "`<name>` is the one place that `<verb> <object>`". It
   **must** contain "the one place" or an equivalent uniqueness claim.
2. **Role.** One Wirfs-Brock stereotype (information holder, service provider, structurer,
   coordinator, controller, interfacer), optionally two. It **should** be stated; it tells a reader
   at once whether decisions or data belong here.
3. **Responsibilities.** 3 to 9 lines, each "knows / does / decides `<object>`". Each line **must**
   be specific enough that a piece of work either falls under it or does not. A responsibility
   **must** appear in exactly one charter in the project.
4. **Secrets.** What this part hides that may change without others noticing (the format of X,
   which library moves bytes). Phrased without technology names: "how machines reach each other".
   **Should** be present; it is the strongest placement signal.
5. **Never.** Non-responsibilities, each "never `<thing>`: `<owner>` does". Each line **must** name
   the owning subsystem, or "nowhere in `<project>`" with the project non-goal it follows from.
   A "never" that names no owner leaves a hole the placement test cannot close.
6. **Collaborators.** Relies on / relied on by, by role ("asks the holder"), not by API. **Should.**
7. **Goals served.** Table of project goal id → how. **Must.**
8. **Success.** Observable outcomes of this part. **Must**; they **should** be checkable through the
   project journeys or the part's own scenarios.

### 4.3 Placement test (for the deputy, the router, any agent)

Given a piece of work W, first split W into statements by the tests of section 2. For each
statement:

1. For each charter, mark **owns** if W falls under a responsibility or touches a secret, **forbids**
   if W falls under a "never".
2. Exactly one owns, none forbids → it belongs there.
3. One owns, another forbids → the forbidding line names the owner; follow it; if it names a
   different owner, the charters disagree → charter defect (step 6).
4. Several own → the charters overlap. Do not place; fix the charters (decision ladder).
5. None owns → ask: does W share a reason to change with one charter's secret? Yes → widen that
   charter (a vision change, ordinary risk). No → W is a new secret: propose a new subsystem with a
   draft charter, and its row in the project TECHNICAL. If every candidate forbids W and the
   project non-goals forbid it too → W is out of scope: say so.
6. A charter change that moves a responsibility from one subsystem to another **must** go up the
   decision ladder; it is not low-risk by default.

A flat project runs the same test with one charter (the project VISION's goals and non-goals):
steps 1-5 reduce to "in scope / out of scope / needs a vision change". The router above projects
can run it with project visions as charters, which is exactly the human's "conflict for the user"
case in step 4.

**Quality checks for the set of charters:** no responsibility in two charters; every "never"
resolves to an owner or a non-goal; every project functional area is owned by some charter.

## 5. "Strictly more, yet unsurprising", as content rules

**VISION → FUNCTIONAL adds:** actors and their permissions, named concepts (terms), triggers and
responses, user-visible limits, journeys. It **must not** add a goal, a kind of person, or
anything a non-goal forbids.
- Unsurprising rule: a reader of the vision could have predicted *that* the requirement exists
  (not its details). Test: for each requirement, name the goal it serves and the sentence of the
  vision that motivates it. No sentence → the vision **must** gain the motivation (not the concept
  itself), or the requirement goes.
- Strictly-more rule: a requirement that only restates a goal in "shall" form adds nothing; it
  **should** be refined until it has a trigger and a checkable response.

**FUNCTIONAL → TECHNICAL adds:** parts, mechanisms, formats, technologies, internal numbers,
reasons, attack analysis. It **must not** add observable behaviour.
- Unsurprising rule: every technical element realises a requirement or a technical constraint.
  Test: "would a user or caller notice if this changed?" Yes and not in FUNCTIONAL → FUNCTIONAL
  **must** gain it first.
- Strictly-more rule: every requirement has a "how" somewhere in a TECHNICAL (project or
  subsystem) or is explicitly "not designed yet" with the step that needs it.

**Project → subsystem** is the same pair rule one level down: the subsystem charter adds
responsibilities and secrets the project TECHNICAL's row implies; its FUNCTIONAL adds the
behaviour of its offer; its TECHNICAL adds signatures.

## 6. watane's documents against these criteria

**Good:**
1. The "never" boundaries of `log/VISION.md` name the owner: "Never a network client ... Moving
   bytes is `dist`"; "Never the place that asks. ... Its caller (`dist`) asks the app". This is the
   closed charter section 4 asks for.
2. "Goals served" tables in every subsystem vision trace each part to V-ids.
3. `net/FUNCTIONAL.md` uses EARS ("When ..., net shall"), a `Traces:` line per requirement, and a
   scenario table naming requirements; its header states the layering rule.
4. `spec/FUNCTIONAL.md` declares "without technology" and opens with a terms table.
5. `spec/TECHNICAL.md` section 2 is a real module guide: reason to exist, depends on, and "never"
   rules between parts; "the exact interface of a subsystem is in its own TECHNICAL, and only
   there".
6. `net/TECHNICAL.md` 13 states each decision with a reason and, where costly, its undo.

**Intrusion or misplacement:**
1. *Records in vision.* `spec/VISION.md`: "(agentic-harness VISION; N3)" and "Step 7 is the build
   plan's own 'real world' step (`factory/PLAN.md`)"; step 11 listed before step 6 shows the plan's
   numbering leaking into the order of work. Fails the record test.
2. *Technology in vision.* `net/VISION.md`: "Its node key signs only the forms of `TECHNICAL.md`
   4.3, ... and what iroh signs with it". `host/VISION.md`: "asks for a confirmation through a
   trait". The responsibility ("never shows a window") is right; "iroh", "trait" and the section
   reference fail the rebuild test. Vision citing TECHNICAL also inverts the precedence.
3. *Technology and plan in functional.* `spec/FUNCTIONAL.md` F-MAKE-4: "a fake `claude` instead
   (step 11, stage B), and a scripted OpenAI stream from stage D (`dev/TECHNICAL.md` question 15)";
   F-PUB-8: "the raw URL ... GitHub Pages". The observable part ("the preview offers a stand-in
   for the participant's agent account") is functional; the rest is TECHNICAL or plan.
4. *Records in project TECHNICAL.* Decisions W20-W28 carry "(step 5, S32)", "S26 draft"; W35 ends
   "Designed in S73"; section 2 says "S1 members are `pkg`, `host`, and `dev`" and pins
   "Wasmtime (48.0.8)" (code test: belongs in `Cargo.toml`). Most W rows also lack a reason
   column, unlike net's ND rows.
5. *Records in subsystem TECHNICAL.* `net/TECHNICAL.md` 9 "N1 notes (built)" and 12 "Answered by N1
   against iroh 1.4.1 ... (`q1a_blobs_by_reference_keep_no_second_copy` ...)": history and test
   names as the body of a contract. The rules they produced belong in 4-5; the narrative in a
   record. This is the main reason the file is 10.5k words.
6. *Missing charter parts.* No subsystem vision has an explicit responsibilities list or secrets;
   responsibilities hide in "Why". `pkg/VISION.md`'s "never" lines mostly name owners, but
   "decides trust, or what a participant approves" names none. The placement test therefore
   cannot be run mechanically today.

## 7. Templates

Headings with one line each. (P) project only, (S) subsystem only; unmarked: both.

### VISION
```
# <name>: vision
<statement>     (P) For whom, what it is, unlike what. (S) Mission: "<name> is the one place that ...".
## Why          The problem and why now (P); why this part exists, from the project TECHNICAL row (S).
## Role         (S) One or two role stereotypes.
## Goals        (P) Numbered outcomes V1..Vn for named kinds of people.
## Goals served (S) Table: project goal id -> how this part serves it.
## Responsibilities (S) 3-9 lines, "knows / does / decides <object>", each unique in the project.
## Secrets      (S) What it hides that may change, without technology names.
## Never        (S) Non-responsibilities, each naming who owns it instead.
## Non-goals    (P) What the product will not be; each violable by a requirement.
## Collaborators (S) Relies on / relied on by, by role.
## Order of work (P, should) Priority between goals; no status.
## Success      Observable outcomes of the current horizon.
## Later        (may) What waits, and for what.
```

### FUNCTIONAL
```
# <name>: functional specification
<one paragraph>  What this covers; "free of technology"; how ids are cited.
## Terms         Each new term once (S: only terms new to this subsystem).
## Requirements  Grouped by goal or step; EARS; stable ids (S: prefixed); Serves:/Traces: lines.
## Quality       Observable qualities (refusals, offline, limits a person sees).
## Journeys      (P) One per success criterion, naming requirements.
## Scenarios     (S) Table: scenario -> requirements it tests.
## Later         Requirements sketched only to keep the way open.
```

### TECHNICAL
```
# <name>: technical specification
<one paragraph>  How this realises FUNCTIONAL; which ids it cites.
## Constraints   (P) Stack, platforms, mandated choices. (S) Crate facts others rely on.
## Parts         (P) Table: name, reason to exist, depends on, step; dependency rules.
## Flows         (P) What passes between parts.
## Interface     (S) Public signatures, only here.
## Formats       Byte-level formats this level owns.
## Behaviour     (S) Per requirement group: algorithm, limits, errors.
## Security      (P) Model: assets, attackers, boundaries, not protected. (S) Properties held.
## Provides / Needs (S) To and from other subsystems.
## Test plan     (S) Requirement -> test kind and location rule.
## Decisions     Rule in force | reason | undo cost. No dates, no slice ids.
## Not designed yet  Open questions with the step that needs them; answered ones are removed.
```

## 8. Handoffs

- **Obligation vocabulary:** whether "shall" in EARS requirements and "must" in skill rules are the
  same word; how "never" in charters maps to must-not.
- **Consistency over time:** the trace checks named above (goal ↔ area, requirement ↔ journey,
  requirement ↔ technical "how", charter ↔ parts row); the "new concept needs vision motivation"
  rule; moving answered questions and decision history out of contracts on each change.
- **Router:** section 4.3 with project visions as charters is a candidate alignment test.
