# Context for the spec-system research (shared by every research agent)

Written 2026-11-23. This is the brief every researcher reads first; your own task names your part.

## Who and what

The human (call them "the human") runs a "software factory": Claude Code agents, plus OpenAI
Codex, build software from specifications. The generic factory lives in
`/Users/merlijn/Documents/local-projects/watane-mods/factory/` (read `README.md` and
`skills/deputy/SKILL.md` there for how it works today). Projects it serves are listed in
`/Users/merlijn/Documents/local-projects/watane-mods/projects.toml`. The most mature example of the
document scheme below is `/Users/merlijn/Documents/local-projects/watane` (read its `AGENTS.md`,
`spec/VISION.md`, `spec/FUNCTIONAL.md`, `spec/TECHNICAL.md`, and one subsystem's three, e.g.
`net/VISION.md`, `net/FUNCTIONAL.md`, `net/TECHNICAL.md`). Look at them as real examples, with their
strengths and flaws, not as the answer.

## The document scheme (already in use)

- Three documents per project: **VISION** (why), **FUNCTIONAL** (what), **TECHNICAL** (how).
- Precedence: vision > functional > technical > code. When two disagree, the lower one is fixed.
- Optional hierarchy: a project may split into subsystems, each with its own three documents.
  Project level beats subsystem level. Hierarchy is a feature used when a project gets complex,
  never a requirement: every rule and skill must work for a flat project too.
- When a cross-axis conflict arises (e.g. a change that agrees with the project's technical spec but
  clashes with a component's vision), there is deliberately NO fixed rule: an agent judges it,
  records why, and escalates when unsure.
- A product-owner agent ("deputy") cuts vertical slices of work across subsystems, respecting all
  documents; a foreman agent builds each slice.

## What the human asked for (their words, lightly edited)

### 1. Quality criteria and maintenance skills for the documents

"I want to have the right quality criteria for each of the envisioned documents. [...] for each of
these documents, do the proper research and make a proposal for what exactly should be in there and
what should not be in there. The research should be the basis for some skill(s) that maintains each
of these documents. What's really important is that we provide the right level of autonomy and
constraint to the agent that follows these rules. So the level of obligation should be extremely
accurate, for every rule that we write down.

What's also really important is the consistency across these documents. A functional specification
should be a logical extension of the vision. It should be unsurprising if you have read the vision.
Similarly, the technical specification should be unsurprising if you've read the functional
specification, but each of these is going to be strictly more than their predecessor. And this
consistency needs to be maintained over time. So if we extend the functional specification and this
introduces a new concept that was not named in the vision, then it should be named in the vision in
some way. Not necessarily the concept itself, but the motivation for why we need the concept needs to
be in the vision. Likewise, it would then need a technical specification for how we are going to
implement it. In summary, we need the proper criteria to capture for each of the documents and
ensure their consistency, build skills that allow us to incrementally maintain this set of documents
over time.

I certainly want to retain this idea of potential hierarchical organization. That also informs what
should be in there. For example, the vision of a subsystem within a project should clearly identify
what the roles and responsibilities are of the component and what they're not. It should be
immediately obvious from the vision what you can expect of that component and what you should not be
putting in there. And from that of all the components, you can infer where it is best placed or
whether a new component is needed. The hierarchy is not a requirement, but a feature [...] whatever
router we define, and whatever document maintenance skills we build, should be compatible with
either."

The documents are to be kept up to date **conversationally**: the human talks, an agent integrates
what was said into the right document(s). The human notes that LLMs follow instructions very
literally, so every statement needs the right qualifier (must / should / may / might be the case),
and the agent must set and adjust that level accurately.

### 2. Decision making

- "Agents decide autonomously whenever the decision leans into being low risk, easy to revert, and
  generally in agreement with the vision, then the functional, then the technical specification."
- "If the agent is not confident because it breaks some of the above constraints, then go into a more
  expensive deliberation phase. Both Codex and Claude gather arguments and build a deliberation tree
  for the positions, the different options for a decision point. If they can come to a rational
  conclusion, I accept their conclusion."
- "If that is not sufficient, I need to be involved. I want a clear, self-contained description of
  the problem. No cryptic references, just a clear and concise explanation of the context of our
  decision. Then the options, and concisely the most persuasive arguments for each."
- The same ladder holds for conflicts rules cannot settle (the cross-axis example above): a measured,
  deliberative response; trusted if the agent finds one, the human's if it is not confident.

### 3. Work decomposer (a router above all projects)

"I open a new session in a home repository that describes all my active (and archived) projects with
their absolute paths. Every message I send is held against my projects to identify whether any should
be included into the new context (the alignment phase). The decomposer autonomously finds the best
matches and sends the full context to the project's agent together with its proposed decomposition:
the part it tries to assign to that project. The project agent responds with full knowledge of its
project and counter-proposes what role it can play in the larger context. A narrowing should
generally be fine if it widens into an already agreed decomposition [read: a project may shrink its
part when another already-agreed part covers the rest]. Suggesting that it takes over
responsibilities that another project sees itself fit for is a conflict for the user.

Once a project is added to the context, it is added as a subsession, and generally kept in the loop of
all communication. The decomposer shares every message together with its proposed decomposition and
what part is relevant for that project. Somewhat redundant, but every project understands the whole
context and its part.

This is my proposition, but I would really enjoy a critical review of it. For example, there may be
messages I do not need to share with all projects in the context, but I have no good criteria for
what should and should not be shared."

Earlier ideas from the original chat: the router must say explicitly where each message went; it must
notice when a follow-up no longer fits the agreed split and reopen it; it must notice when no project
covers something and propose a new project with a draft vision, which always needs the human's
approval; negotiation gets a round limit (e.g. two) before it goes to the human (a contract-net-like
protocol). The original intent stays tracked above the split so someone checks the parts deliver it.

## Rules for every researcher

- Do real research: primary sources (standards, papers, well-known practitioner writing, docs of the
  tools that exist), not memory alone. Cite each source with a URL. Say where evidence is thin.
- Ground it in this setting: agents that read these documents literally, Claude Code skills (a
  `SKILL.md` with instructions an agent follows), Codex as a second vendor, a human who wants few but
  good interruptions.
- Be critical: name what would not work and why. Recommend; do not just survey.
- Keep it compact and concrete: proposed rules written as they would appear in a skill, with the
  obligation word you mean. Aim for 1500 to 3500 words.
- Write your report only to the file your task names. Do not edit anything else; do not commit.
