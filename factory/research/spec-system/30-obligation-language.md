# 30. Obligation and certainty language

Research for the spec system (brief: `00-context.md`). Question: which words give an agent exactly
the autonomy and constraint the human means, how a maintaining agent sets those words from
conversation, and how a reviewer checks them. Written 2026-11-23.

## 1. What the sources say

**Standards.**
- RFC 2119 defines MUST, MUST NOT, SHOULD, SHOULD NOT, MAY (and the synonyms SHALL, REQUIRED,
  RECOMMENDED, OPTIONAL). SHOULD means "there may exist valid reasons in particular circumstances
  to ignore" the item, "but the full implications must be understood and carefully weighed".
  RFC 8174 adds that the words carry that meaning "when, and only when, they appear in all
  capitals". The capitals solve a problem of IETF prose: authors use "must" casually and could not
  stop. ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119), [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174))
- ISO/IEC Directives Part 2 (clause 7) limits provisions to closed verbal forms: shall /
  shall not (requirement), should / should not (recommendation), may / need not (permission),
  can / cannot (possibility or capability). "must" is reserved for external constraints, not the
  document's own requirements, and "can" is not to be used for permission.
  ([ISO house style](https://www.iso.org/ISO-house-style.html),
  [Directives Part 2](https://www.iso.org/sites/directives/current/part2/index.xhtml); I could not
  fetch the 2021 text itself, so the "must" detail rests on the 2004 Annex H and secondary sources.)
- NASA Systems Engineering Handbook, Appendix C: shall = requirement, will = fact or purpose,
  should = goal; avoid "as appropriate", "etc.", "and/or", "but not limited to", "-ly" words,
  "this/these"; minimise TBD, use a best estimate marked TBR with "a rationale, an owner and a
  deadline"; every requirement carries "an intelligible rationale, including any assumptions".
  ([NASA](https://www.nasa.gov/reference/appendix-c-how-to-write-a-good-requirement/))
- INCOSE Guide to Writing Requirements (v4) has rules against vague terms (R7), escape clauses
  such as "where possible", "as appropriate", "if necessary" (R8), open-ended clauses (R9) and
  absolutes such as "always", "never", "100%" (R26). I reached only summaries, not the guide.
  ([summary sheet](https://www.incose.org/docs/default-source/working-groups/requirements-wg/guidetowritingrequirements/incose_rwg_gtwr_v4_summary_sheet.pdf),
  [Jama overview](https://www.jamasoftware.com/requirements-management-guide/writing-requirements/incose-requirements-writing-guide/))
  ISO/IEC/IEEE 29148 has the same kind of list ("requirements language criteria": superlatives,
  subjective language, loopholes such as "if possible"); the standard is paywalled, and I rely on
  [Femmer et al., Requirements Smells](https://arxiv.org/pdf/1611.08847) for its content.
- EARS (Mavin et al., RE'09) puts the condition before the response: `While <state>`,
  `When <trigger>`, `If <unwanted condition>, then`, `Where <feature>`, then "the system shall
  ...". One trigger, one actor, one response per sentence.
  ([Wikipedia summary](https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax),
  [Manchester record](https://research.manchester.ac.uk/en/publications/easy-approach-to-requirements-syntax-ears/))

**Legal drafting.** "shall" is ambiguous: it is used for must, may, will and even "is", and is
not spoken English. The US plain-language guidelines say "must" for an obligation, "must not" for a
prohibition, "may" for discretion, "should" for a recommendation
([plainlanguage.gov, archived](https://github.com/GSA/plainlanguage.gov/blob/main/_pages/guidelines/conversational/use-must-to-indicate-requirements.md)).
The 2007 restyling of the Federal Rules of Civil Procedure removed every "shall" and chose
must / may / should case by case; for Rule 56 the choice "should" was later judged wrong and
reverted in 2010 ([Gensler, "Must, Should, Shall"](https://core.ac.uk/download/232680428.pdf),
[uscourts.gov](https://www.uscourts.gov/node/2876)). Lesson: the translation from a vague source
word to a precise one is a judgement, and the wrong level is a real defect that someone has to
notice later.

**Deontic logic, only the useful parts** ([SEP, Deontic Logic](https://plato.stanford.edu/entries/logic-deontic/)).
Three operators suffice: obligation O, permission P, prohibition F, with F(x) = O(not x) and
P(x) = not O(not x). Two results matter for us. (1) *Defeasible* rules: a rule holds unless an
exception applies, and a more specific rule beats a general one; exceptions must therefore be
written, and finite, or the agent invents them. (2) *Contrary-to-duty* obligations: what to do once
a must has been broken (Chisholm's paradox). A must that guards something should say what happens
on breach, as the deputy's "a push to `main` ... stop the slice and tell the human at once" does.

**How current models react.**
- Anthropic's prompting guide for current Claude models: "Where you might have said 'CRITICAL: You
  MUST use this tool when...,' you can use more normal prompting such as 'Use this tool when...'";
  models "might now overtrigger. The fix is to soften any aggressive language". It also gives
  "NEVER use ellipses" as the *less* effective form and the same rule with its reason as the more
  effective one: "Claude can generalize from the explanation."
  ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-4-best-practices))
- Claude Sonnet 5 "interprets prompts literally and explicitly ... It does not silently generalize
  an instruction from one item to another"; "state the scope explicitly". A review prompt that says
  "only report high-severity issues" is followed "more faithfully than earlier models did", so recall
  drops. ([Prompting Claude Sonnet 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5))
  Consequence: a soft word is obeyed as written too; a "should" will be treated as a real default,
  not as noise.
- OpenAI's GPT-5 guide: "contradictory or vague instructions can be more damaging to GPT-5 than to
  other models", and Cursor found "Be THOROUGH ... the FULL picture" counterproductive and softened it.
  ([GPT-5 prompting guide](https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_prompting_guide))
- Instruction conflicts: models are trained to rank sources (system > user > tool output;
  [Wallace et al. 2024](https://arxiv.org/abs/2404.13208)), but within one level they do badly:
  IHEval reports "a sharp performance decline when facing conflicting instructions"
  ([arXiv 2502.08745](https://arxiv.org/abs/2502.08745)); ConInstruct finds models "rarely
  explicitly notify users about the conflicts" ([arXiv 2511.14342](https://arxiv.org/abs/2511.14342)).
  So conflicts between rules must be removed by the writer, and the key must say what the agent
  does when it still meets one.
- Hedges: models are very sensitive to epistemic markers in prompts (accuracy shifts of over 80%
  across 50 markers; certainty markers lowered accuracy)
  ([Zhou, Jurafsky, Hashimoto, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.335)).
  And when models *rewrite* text, they strip hedges: LLM summaries were about five times more likely
  than human ones to overgeneralise, newer models worse
  ([Peters & Chin-Yee 2025](https://arxiv.org/abs/2504.00025)). This is the main risk for an agent
  that turns conversation into specs: it will promote "I think maybe" to a rule unless told not to,
  and checked.
- Capitals: I found no controlled study of capitalised MUST versus lowercase must in prompts. The
  evidence against capitals is vendor guidance (above), not experiment. Evidence is thin here.

## 2. Recommendation: the vocabulary

**Use lowercase, defined words, and no capitals.** Reasons: the vendors of both models we use say
emphasis now overtriggers; RFC 8174's capitals exist to separate defined from casual use, and we
can get the same separation by forbidding casual use (a closed vocabulary, checked by a reviewer);
and capitals invite an escalation ladder (MUST, then **MUST**, then CRITICAL) that the key cannot
define. One cost: harness prompts and some skills already use capitals, so agents see both styles.
The key says capitals carry no extra weight.

**Use "must", never "shall".** "shall" is ambiguous in ordinary English, is not how the human
speaks, and models read text as ordinary English. We deliberately part with ISO here (ISO keeps
"must" for external constraints); our documents have no such distinction to make.

**Two registers, one meaning.** Skills address an agent ("you"), specs describe a product. The
vocabulary covers both:
- In a skill, a bare imperative ("Commit by path") is a must. "never" and "do not" are must not.
- In a spec, a present-tense statement of what the product does ("watane never hides a failed
  verification") is a decided requirement: the implementer must build it so. Modal words in specs
  then mostly speak of *product actors* ("the participant may withdraw a grant"): there "may" is a
  permission the product grants, and "can" is a capability. The implementer's own freedom is
  expressed with should / may about the design ("the store should be append-only").

### The closed vocabulary

| Word | What the agent may do |
|---|---|
| **must** (bare imperative, "always" with a scope) | Do it. Deviate only with the approval of the rule's owner (the key names the owner; by default the human). If you cannot comply, stop that path, take the option that keeps the others open, and escalate. |
| **must not** ("never", "do not") | Never do it, under the same terms. |
| **should** ("by default", "prefer") | The default. You may deviate when this situation has a reason the rule did not foresee; write the reason where the rule says (else in the decision log). Not for convenience, cost of effort, or taste. Unsure whether the reason is good enough: use the decision ladder (deliberate, then the human). |
| **should not** ("avoid") | The same, inverted. |
| **may** | Permission: your choice, no record needed. Not a hint that you ought to. |
| **need not** | Explicitly not required; replaces "may not" (which reads as both "is not allowed" and "might not"). |
| **can / cannot** | Possibility or capability, never permission. In specs: what a product actor is able to do. |
| **unless / except** | Introduces the complete list of exceptions. No exception exists that is not written. |

Words outside the vocabulary do not appear in rules: "shall", "ought", "is expected to", "try to",
"if possible", "where appropriate", "ideally", "make sure", "it is important that", "critical",
"might", "perhaps". Quoted text and code blocks are exempt.

**Conflicts between rules.** In this order: a higher document beats a lower one (vision >
functional > technical > code); project beats subsystem; must beats should; a specific rule beats a
general one at the same level. Two rules at the same level and specificity that still clash are a
defect: take the option that satisfies the stricter one or keeps both open, record the clash, and
report it. Cross-axis conflicts (the brief's example) are not settled by this order: they go to the
decision ladder, as the human asked.

## 3. The certainty axis

Obligation says what an agent may *do*; certainty says how far a statement may be *relied on*.
They are separate: "the wire format must be CBOR" can be decided or assumed. Three levels, one more
than most schemes, none more than needed:

| Level | Meaning | Marking | What depends on it |
|---|---|---|---|
| **decided** | The human (or the decision ladder) settled it. | Unmarked. Default. | Anything. |
| **assumed** | Acted on, not yet confirmed: a best estimate, a hypothesis, a number given as "e.g.". | `(assumed)` at the end of the sentence, or `(assumed: <how it is checked>)`. | Work may build on it. Work that would be costly to undo if it is wrong checks it first. When evidence contradicts it, say so at once. |
| **open** | Not decided; options are known or not. | An entry in the document's `## Open` list: `O-<n> <question>. Options: ... Owner: ...`. Inline, refer to it: `(open: O-3)`. | Nothing costly to undo. Build only the option that keeps the others open. |

"Hypothesis" is folded into *assumed* with a check named (`(assumed: the spike S12 tests it)`).
NASA's TBR (best estimate with owner and deadline) is the same idea. A vision may state *bets*:
those are decided as direction, and their outcome is assumed; write them as "we bet that ...
(assumed: <evidence that would show otherwise>)".

**How they combine.** An obligation inherits the weakest certainty under it. "must" on an assumed
fact is a must until the assumption fails; then the agent stops relying on it and escalates rather
than keeps obeying. No obligation word goes on an open point: an open point names options, not a
rule. Keep markers rare: if more than a few sentences per section need `(assumed)`, the section is
not ready and belongs in `## Open` as a whole.

## 4. Setting levels from conversation

The maintaining agent maps the human's words by *what they mean to allow*, never by the word they
used: the human said "should be compatible with either" where the brief itself restates it as
"must work for a flat project too". Lexical mapping fails both ways.

### Rules for the maintaining agent (as they would appear in the skill)

- Record each statement at the level the human's words clearly carry. When two levels fit, record
  the weaker one, mark it `(assumed)`, and ask (batched with other questions, at the end of the turn).
- Never strengthen a level (may to should, should to must, assumed or open to decided) without the
  human's own words in this conversation that carry the stronger level. Summarising and moving text
  between documents are the moments this happens unnoticed: compare the level before and after.
- You may weaken certainty, never obligation, on your own: when evidence contradicts a decided fact,
  add an `## Open` entry citing the evidence and keep the rule in force until it is decided. Weaken
  an obligation only when the human says so, or when a higher document forces it; then report the
  change in one line.
- Ask before you change any must or must not, and before any change to a security check or a vision
  statement, whatever the human's phrasing.
- When the human's words clash with a higher document, record nothing yet: ask, quoting both.
- Each must and should you write carries its reason (section 5); when the human gave none, ask for it
  or write `(reason: not given)`.

### Mapping table (examples from the brief)

| The human said | Level recorded | Why |
|---|---|---|
| "I certainly want to retain this idea of potential hierarchical organization" | must (decided): skills support subsystem hierarchy | "certainly want" is a commitment |
| "The hierarchy is not a requirement, but a feature" | may: a project may split into subsystems; must: every skill works for a flat project | permission for projects, obligation for skills |
| "whatever router we define ... should be compatible with either" | must | the brief restates it as "must work"; "should" here is emphasis, not a default. Ask if unsure. |
| "Not necessarily the concept itself, but the motivation for why we need the concept needs to be in the vision" | must for the motivation; may for naming the concept | "not necessarily" = need not / may; "needs to" = must |
| "it really has to" | must | |
| "that is not to say it must be" | may (or need not) | explicit denial of must |
| "A narrowing should generally be fine if it widens into an already agreed decomposition" | may, with the condition written as its scope: "A project may narrow its part when an agreed part covers the rest; otherwise it escalates." | "generally fine" grants permission; the "if" is the scope |
| "Suggesting that it takes over responsibilities that another project sees itself fit for is a conflict for the user" | must: escalate to the human | a named class of decisions that is the human's |
| "proposing a new project ... always needs the human's approval" | must not create a project without approval | "always" with a clear scope |
| "If they can come to a rational conclusion, I accept their conclusion" | may: the agents decide after deliberation | permission |
| "negotiation gets a round limit (e.g. two)" | must: a limit exists (decided); two (assumed) | "e.g." marks the number as an estimate |
| "there may be messages I do not need to share ... I have no good criteria" | open: `O-n` which messages a project needs | the human says it is unknown |
| "This is my proposition, but I would really enjoy a critical review of it" | assumed (the whole router design) | invites change; nothing in it is decided yet |
| "I think maybe ..." | open, or assumed if work needs a default; never a rule | hedge |
| "What's really important is ... the right level of autonomy" | not a rule: it is a goal, goes to the vision with its reason | importance is priority, not obligation |

## 5. How to write a rule

**Shape.** `[When/If <scope>,] <actor> <obligation word> <action>[, unless <exceptions>]: <reason>.`
The condition first (EARS), one actor, one action, the exceptions closed, the reason last and short.
Example from the deputy skill, already in this shape: "Commit it by path ..., never `-a` or
`add -A`: another session may have edits in that checkout."

**Why the reason.** Anthropic's guidance and the "ellipses" example: a reason lets the model apply
the rule to cases the writer did not list, and to *not* apply it where the reason does not hold. For
literal models (Sonnet 5, GPT-5) the reason is also the only defence against applying a rule outside
its intended scope. The reason must not become a loophole: write it as a fact ("cloud teams start
from `origin/main`"), not as a goal the agent could meet another way ("to keep things in sync").
For a must, the reason explains; it does not license deviation when the agent thinks the reason does
not apply. For a should, it is exactly what the agent weighs.

**For a must that guards something, add the breach line** (contrary-to-duty): what to do once it
has been broken.

**Anti-patterns**, each with the fix:
- *Stacked emphasis* (CRITICAL, IMPORTANT, capitals, bold on rules, "you MUST always"):
  overtriggering; delete the emphasis, add the reason.
- *Unbounded always / never*: "Never let a slice wait idle" also covers the case where waiting is
  the only safe move. Give a scope or the exceptions.
- *Rules without scope*: "Keep it lean". Name who, when, and what.
- *Double negatives and "only"*: "Ask the human only to ..." folds a must ("ask in these cases") and
  a must not ("do not ask in others") into one word. Write both.
- *Escape clauses*: "if possible", "where appropriate", "as needed", "reasonable". Either it is a
  should (say so) or the condition is known (write it).
- *Hedged numbers*: "at least about 1,500". Pick: a floor (must) or a target (should).
- *Exceptions far from the rule*: a "never" in one section with its exception in another. Put
  "unless" in the same sentence, or a pointer to the exception.
- *Indicative ambiguity in skills*: "You do not build" can be read as a description. Use the
  imperative or "must not".
- *Modal words for product actors that look like agent rules*: in specs, "may" about a product actor
  is fine; about the implementer, use the vocabulary.

## 6. The obligation key (paste at the top of a skill or spec)

```
## How to read the rules here

Rules use these words and no others. Capitals and bold add nothing.

- must / a bare imperative / "always" (with its scope): do it. Deviate only with the approval of
  <owner: the human>. If you cannot comply, stop that path, take the option that keeps the others
  open, and escalate.
- must not / never / do not: never do it, on the same terms.
- should / by default / prefer: the default. Deviate when this case has a reason the rule did not
  foresee, and write the reason in <where: the decision log>. Effort, cost or taste is no reason.
  Unsure: deliberate, then ask.
- should not / avoid: the same, inverted.
- may: your choice; no record. need not: not required.
- can: possible or able, never permission.
- unless / except: the complete list of exceptions.

Statements are decided unless marked. "(assumed)" means acted on but unconfirmed: check it before
anything costly to undo depends on it, and report evidence against it. "(open: O-n)" means
undecided: build only what keeps the options open.

When two rules clash: the higher document wins, then must over should, then the more specific
rule. If they still clash, satisfy the stricter one, record the clash, and report it.
```

In a spec, add one line: "Statements of what the product does are decided requirements; 'may' and
'can' about a person or a mod describe what the product allows or enables."

### Reviewer checklist (apply to every rule)

1. Does it use only the vocabulary? Any "shall", "try to", "if possible", "ideally", capitals or bold
   for weight?
2. Is the level the one the source carries (the human's words, or the higher document)? Was anything
   strengthened compared with the previous version or the conversation?
3. Is the scope explicit (who, when)? Is every "always" and "never" bounded?
4. Are exceptions closed and next to the rule?
5. Does every must and should carry a reason stated as a fact? Is the reason too broad, so it
   becomes a loophole?
6. Does a guarding must say what to do on breach?
7. Is it one actor and one action? Any double negative, or an "only" hiding two rules?
8. Is it testable: could a reviewer tell from a transcript whether it was followed?
9. Does it conflict with another rule at the same level? Is the resolution written?
10. Is its certainty right: decided unmarked, assumed marked, open in `## Open` with no obligation word?
11. For a should: does it say where the deviation reason is recorded (or does the key cover it)?

## 7. Audit of current rules

Levels: **ok** (accurate), **fix** (rewrite given).

**`factory/skills/deputy/SKILL.md`**

1. "you decide what a project builds next, from its specs, and they veto what you write under
   `Deputy decisions`" — **ok**: a permission with its record and the human's veto.
2. "You do not build: each slice goes to a build team" — **fix** (indicative in a skill, reads as a
   description): "You must not write the slice's code yourself: each slice goes to a build team, so
   that the other vendor reviews work you did not write."
3. "else ask the human which one, listing `projects.toml`" — **ok**.
4. "Commit it by path ..., never `-a` or `add -A`: another session may have edits in that checkout."
   — **ok**, the model rule: scope, prohibition, reason as fact.
5. "After every commit on `main`, `git -C "$P" push origin main`: cloud teams start from
   `origin/main`." — **ok**.
6. "A draft spec is not yet a contract: its open points go to the human (section 5) before a build
   slice depends on them." — **ok**, and it is the certainty axis already: open points block
   dependence. With section 3 it would read "(open: O-n) points go to the human ...".
7. "Aim for one whole capability: at least about 1,500 lines of code and tests." — **fix** (hedged
   number, level unclear): "A slice should be one whole capability, about 1,500 lines of code and
   tests or more: each slice pays a fixed cost. A smaller slice needs a reason on its line; a fix that
   guards `main` or unblocks a slice in flight is one."
8. "Codex builds two slices in three ... none by Claude, Claude builds this one; else Codex does."
   — **fix** (the rule and its stated ratio disagree: "none of the last three by Claude" yields Codex
   three in four). Pick one: "... Look at the builders of the last two slices you handed out ...: if
   neither was Claude, Claude builds this one; else Codex does." The level (should, overridable by
   rule 4 with a written reason) is accurate and well expressed.
9. "A team never reviews its own vendor's build, unless that vendor's side is down (below)." — **fix**
   (a second exception, `reviewer =` in the config, sits in another paragraph): "A team must not
   review its own vendor's build, unless the other vendor's side is down (4c) or the project's
   config fixes the reviewer (`[team]`, with its reason)."
10. "Post it verbatim ... Change nothing in it; the review is the reviewer's, you are the mail." —
    **ok**.
11. "After review 5 without `VERDICT: approve`, dispatch nothing more" — **ok**: bounded, with what
    to do next.
12. "check where it pushed ...; a push to `main` or another project's branch is a guard breach: stop
    the slice and tell the human at once." — **ok**, and a good breach line.
13. "*Signed out* ...: never type a password or a code." — **ok** (must not, safety).
14. "do not create or edit environments (an account setting)" — **ok**.
15. "Escalate to the human only if: 1. ... 2. ... 3. ..." — **ok** as a must-not with closed
    exceptions; but item 1 ("cannot answer with confidence") is the decision ladder's middle rung and
    should name it: "1. you cannot answer with confidence after deliberation (the decision ladder)".
16. "Never let a slice wait idle on the human." — **fix** (unbounded never; case 3 above is exactly a
    slice that must wait): "Unless case 3 holds, a slice must not wait idle on the human: have it
    build the option that keeps the others open."
17. "Use `AskUserQuestion` only while the human is at the keyboard ... Never when they said they are
    away." — **ok**: scope is defined.
18. "Merge only when all hold: ..." — **ok**: a must with a closed checklist.
19. "Changing the factory is the human's call ... Propose a change after the same friction line shows
    three times." — **fix** ("after" reads both as "not before" and "then you must"): "You may propose
    a factory change at any time; you must propose one when the same friction line has appeared three
    times. The human decides it."
20. "Agents you start yourself ... run on Sonnet" — **fix** (indicative, no exception, but the
    human's intent is a cost default): "Agents you start yourself should run on Sonnet (`model:
    "sonnet"`): Opus costs more and these tasks rarely need it. Use Opus when a task needs it, and
    say why in its prompt."
21. "hand over when you merged three since you started, or your context is over 150k tokens" —
    **ok**: measurable must.
22. "with throwaway code that is never merged" — **ok**.

**`watane/AGENTS.md`**

23. "When two disagree, fix the lower one at once, in the document that owns the fact, and fix each
    one that cites it." — **fix** (assumes the higher document is right; the brief keeps cross-axis
    conflicts for judgement; "at once" is unbounded): "When two documents on one chain disagree, the
    higher one holds: fix the lower one, and each document that cites the fact, in the same change.
    When the conflict crosses axes (a subsystem's vision against the project's technical
    specification), use the decision ladder instead."
24. "Ask the human only to go against a vision document or to weaken a security check." — **fix**
    ("only" folds two rules, and it disagrees with the deputy's own escalation list): "You must ask
    the human before you go against a vision document or weaken a security check. Decide other
    questions yourself, by the decision ladder (`deputy`, section 5)."
25. "Integration tests are modules of one binary per subsystem ..., never a new `tests/<file>.rs`" —
    **ok**, reason by reference (`factory/README.md`).
26. "A new source file starts with a `//!` line ... `factory/check.sh` fails without one." — **ok**:
    the reason is a fact the agent can check.
27. "`workspace-hack/`: generated by `cargo hakari generate`." (under "Do not touch") — **ok**, but
    add the allowed path: "Do not edit `workspace-hack/` by hand; regenerate it with `cargo hakari
    generate`."
28. "`NOTES.md` ... are records: read them for why, never cite them as the rule, and do not rewrite
    history in them." — **ok**.

Summary of the audit: of 28 rules, 19 are accurate; the 9 to fix fail on four patterns, in order of
frequency: an exception or a second rule hidden elsewhere ("only", an exception in another section),
an unbounded "never", indicative mood read as description, and a hedged or self-contradictory
number. None is over-emphasised: both files already avoid capitals, which this report keeps.

## 8. What would not work

- **RFC-style capitals as the only marker.** Gives casual lowercase "must" a pass and invites
  emphasis creep; vendor guidance says it overtriggers.
- **A fourth or fifth obligation level** ("strongly recommended", "critical must"). The difference
  cannot be defined in terms of what the agent may do, so it becomes emphasis.
- **Lexical mapping of the human's words.** The human's own "should" meant must in the brief; a
  table from words to levels would encode that mistake.
- **Marking certainty on every sentence.** Clutter hides the few that matter; decided is unmarked.
- **Trusting the maintaining agent to keep hedges.** Evidence says rewriting models strip them; the
  "never strengthen" rule needs the reviewer's check 2, run on each change, not just a promise.
