---
name: spec
description: "Interactive planning skill: route a feature, change-set, chore, or spike outline, then save to a .spec file and optionally create a tracking item"
---
# Spec Planning Skill

## Overview

This skill supports two entry paths and one save phase:

1. **Start-from-request mode** — produce and refine a concise numbered outline on every turn
2. **Capture-existing-plan mode** — convert a previously discussed outline or plan into a saved spec
3. **Save phase** — triggered by the user; generate one spec per target repository, verify any shared contract, and offer to create tracking items

**CRITICAL**: You are PLANNING ONLY. Never change code, install or upgrade anything, or run a trial during this skill, even in a scratch copy. A question that needs running code goes to a Spike item.

---

## Entry Mode Detection

Use **Start-from-request mode** when the user is asking to begin planning from a fresh request.

Use **Capture-existing-plan mode** when the user asks to save or generate a spec from prior discussion, with phrases such as:

- "save a new spec based on the outline above"
- "generate the spec from our plan"
- "turn the discussion above into a spec"
- "finalize the outline we worked out"

In Capture-existing-plan mode:

1. Review the conversation for the latest coherent outline, user-approved decisions, codebase findings, research, constraints, non-goals, and open questions.
2. Treat the latest coherent outline as the source of truth unless the user explicitly points to another version.
3. Do not restart planning or re-run the outline loop.
4. Ask clarification questions only under the bounds in Phase 2, Step 2, and never in a way that reopens planning. Otherwise, encode uncertainty as assumptions.
5. Proceed directly to Phase 2.

---

## Phase 1: Outline Loop

### On initial invocation (`$spec <text>`)

1. Read `@AGENTS.md` and `@README.md` silently for project context. Carry forward only details relevant to the described work.
2. Route the item from its criteria as **Feature**, **Change-set**, **Chore**, or **Spike** (see guidelines below).
3. Output a concise numbered outline — nothing else:

```
[Feature | Change-set | Chore | Spike]: <Short title>

1. <Outcome, scope area, or implementation slice>
   - <Acceptance boundary, constraint, affected surface, evidence, or open question>
2. <Outcome, scope area, or implementation slice>
   - <Acceptance boundary, constraint, affected surface, evidence, or open question>
3. ...
```

Aim for 4–7 top-level items. Each top-level item should name one outcome, scope area, or implementation slice. Add 1–2 short sub-bullets only when they preserve important detail that would otherwise be lost: acceptance boundaries, explicit non-goals, affected surfaces, constraints, dependencies, evidence, or open questions. Avoid prose paragraphs, template sections, and exhaustive task breakdowns.

### Outline quality bar

- **Feature outlines** should cover user-visible behavior, explicit non-goals, key acceptance boundaries, likely affected surfaces, and validation evidence.
- **Change-set outlines** should cover the existing behavior, the requested correction or refinement, affected scope, and existing tests or journeys that the change supersedes. For a bug fix, include its reproduction path.
- **Chore outlines** should cover the maintenance objective, current pain or risk, target end state, compatibility/rollback constraints, and validation evidence.
- **Spike outlines** should cover the approved questions, the decisions they inform, probe kinds, and explicit non-goals.

### On every follow-up prompt (until save trigger)

- Incorporate the user's feedback into the outline.
- Re-output the full updated outline in the same format.
- If the user asks for an "updated outline" during broader planning, treat it as a checkpoint and produce this same bounded-granularity outline so it can later be captured into a spec.
- Keep commentary minimal. Only add brief notes below the outline when there is something genuinely useful to flag: an ambiguity that could affect scope, a decision that needs the user's input, or a clarification that would materially improve the plan.

---

## Phase 2: Save Phase

### Trigger

Activate this phase when the user says something like:
- "save to a spec"
- "generate the spec"
- "finalize"
- "save a new spec based on the outline above"
- "turn the discussion above into a spec"
- or any clear intent to produce the final document

### Hidden-complexity check

Run this check in both entry modes once the outline's scope is stable, and always before Step 1. Skip it only for a Spike spec. It does not reopen planning or count against the Step 2 question limit.

Check every indicator below. Add any other you find as `other-<short-name>`.

| Indicator | Applies when |
| --- | --- |
| `moved-base` | Work is ported, extracted or merged onto a base that has changed since the work was written |
| `several-writers` | A field or record the work changes is written by more than one code path |
| `aggregated-or-unknown` | A new value is summed, averaged or otherwise aggregated, or can be unknown |
| `major-upgrade` | A dependency or framework moves to a new major version, or is replaced |
| `baseline-gates` | No recorded run of the repository's quality commands on its default branch can be cited |

An indicator that applies is a spike by default. Treat an indicator you cannot rule out as one that applies. Give each one exactly one disposition:

- `spike`: write a question that names the spec decision it informs.
- `settled`: list every writer or aggregation site as `path:line`, with the search that found them. A summary is not enough. `moved-base`, `major-upgrade` and `baseline-gates` can never be `settled`, because reading does not show what happens when the code runs.
- `not applicable`: give the reason, citing what you read.
- `waived`: only the sponsor waives an indicator. Record the sponsor's reason.
- `probed`: cite the findings of a finished spike.

Show the sponsor every indicator with its disposition and its citation, reason or question in one plain-text message. Wait for the reply. The sponsor approves or declines each spike; a declined spike becomes `waived`.

Record each disposition as one line, `Indicator <name>: <disposition> — <text>`, in this place:

| Disposition | Place in the spec |
| --- | --- |
| `spike` | `## Open Questions`, naming the Spike item or its spec path; this keeps the item out of Ready |
| `settled`, `not applicable` | `Codebase findings:` |
| `waived` | `Assumptions:` |
| `probed` | `Artifacts:`, with the findings URL; the sponsor's resulting choices go under `Decisions:` |

When the sponsor approves a spike, save the planned spec as a draft and save one Spike spec holding all approved questions. If tracking items are created for both, record the planned item as blocked by the Spike item with `gh issue edit <planned item> --add-blocked-by <Spike item>`.

When revising a spec after its spike, replace each `spike` line with a `probed` line, then update scope, criteria and guards from the findings. On any other revision, recheck the indicators the revision affects, and add the record if the spec has none.

### Spike route

A **Spike** answers questions that a later spec depends on. Its deliverable is knowledge, not code. Use this route only for questions approved in the hidden-complexity check or when the sponsor asks for a spike directly.

- Use `@spike.md` with `type: Spike` and the title prefix `Spike:`.
- Write one Spike spec even when its probes span repositories. It is never a spec set and has no contract region.
- Questions replace acceptance criteria. The rules and gate checks for acceptance criteria, Regression Guards, evidence statements and evidence plans do not apply.
- Number questions `Q-1`, `Q-2` and so on. Each names its indicator (or `direct request`), the spec decision it informs, and its probe kind: `trial port`, `trial change`, `data probe` or `baseline gate run`.
- A question may ask for options and tradeoffs. It does not need an answer a command can decide.
- Findings follow `@references/spike-findings.md`.
- A Spike item is Ready when every question names those three things and `## Open Questions` reads `None`.

### Step 1: Generate the spec

Using the current outline as the source of truth, first determine whether the work
targets one repository or a spec set. A **spec set** is two or more specs generated
from a single outline, each targeting a different repository, whose implementations
must interoperate or remain in lockstep.

- If the outline names or implies more than one repository, ask whether the work is
  a spec set and ask the user to confirm the complete target-repository list before
  generating files. Do not infer a partial target list.
- A single-repository spec carries no contract region: produce
  one Markdown document using the template selected by the route, omit the `## Contract (normative)`
  section, and continue with the existing save and tracking-item flow.
- For a confirmed set of N repositories, produce N Markdown documents from the one
  outline using the template selected by the route, with one document targeted to each repository. Keep
  repository-specific implementation guidance outside the contract region.

Use the Spike route above for knowledge questions. For other work, choose exactly one route from the criteria before writing any spec. Work that
adds behavior is a **Feature**; work that changes or corrects existing behavior
is a **Change-set**. Settled maintenance is a **Chore** only when every criterion
is mechanically checkable and a command decides it. Work that both adds and
changes behavior is a **Feature**, unless the sponsor chooses to split it at
spec time; save each part as its own spec with its own route. A large change
that is effectively new behavior is the sponsor's decision at spec time.
An item with a sponsor-judged criterion is a Feature or Change-set, never a
Chore. Route from the underlying behavior, even when its final presentation or
wording needs the sponsor's judgement.
Select `@feature.md`, `@change-set.md`, `@chore.md`, or `@spike.md` for that route. The
route is both the frontmatter `type` and the title prefix. Do not combine
route templates or add optional sections to them. A confirmed spec set adds
only the required `## Contract (normative)` section described below.

Apply these content rules to every generated spec:

- **Frontmatter**: begin the document with a YAML frontmatter block whose first
  line is exactly `---` and which is terminated by a line that is exactly `---`,
  both delimiters with no leading or trailing whitespace, followed by exactly one
  blank line and then the document title. The block contains exactly these nine
  keys, always present, always in this order:
  1. `type` — `Feature`, `Change-set`, `Chore`, or `Spike`, capitalized exactly and matching the
     type word in the title
  2. `status` — `draft`, `revised`, or `superseded`, lowercase
  3. `version` — an integer `1` or greater
  4. `created` — `YYYY-MM-DD`
  5. `updated` — `YYYY-MM-DD`
  6. `source` — `start-from-request`, `capture-existing-plan`, or `revision`,
     lowercase
  7. `tracking` — a list of tracking-item URLs, or `[]`
  8. `supersedes` — a prior spec filename, or `null`
  9. `related` — a list of free text or URLs, or `[]`

  Dates are four digits, hyphen, two digits, hyphen, two digits, zero-padded,
  with no time component and no timezone suffix; a full timestamp is invalid.
  A key with no value is emitted with an explicit empty value — `null` for
  scalars, `[]` for lists. Never omit a key, never add a key, never reorder the
  keys, and never emit a scalar key as an empty string. Frontmatter is the single
  source of truth for type and status, so `## Summary` carries no `Status:` line.
  A document that violates any of these rules is invalid: correct it before
  reporting the save as complete.
- **Title**: prefixed with the route (e.g., "Change-set: Fix login crash", "Feature: Add dark mode")
- **Summary**: type, intent, value, and current context
- **Source and evidence**: exactly one `## Source and Evidence` section, placed
  immediately after `## Summary` and immediately before `## Scope`, containing
  these five labelled bullets, always present and in this order: `Decisions:`
  (choices the user made or confirmed during planning), `Codebase findings:`
  (file paths, symbols, or behavior observed by reading the repository),
  `Artifacts:` (logs, command output, screenshots, traces, or failing tests),
  `Research:` (external links or documentation consulted), and `Assumptions:`
  (statements believed true but not verified). Never invent evidence: a bullet
  with nothing verified is written as `None recorded.` — it is not deleted and it
  is not filled with plausible content. Anything that would require codebase
  inspection to confirm, and was not inspected, belongs under `Assumptions:`,
  never under `Codebase findings:` or `Artifacts:`. Cite
  sponsor decisions and governing-document rules here rather than restating
  them as outcomes.
- **Scope**: in scope, out of scope, affected surfaces. Put configuration values under `### In Scope` unless they are outcomes to verify. List an edge case there only when the specified change introduces that failure mode; entries are non-binding unless promoted to an acceptance criterion.
- **Route-specific details**:
  - Feature: users/personas, user story, behavior, UX/API/data states
  - Change-set: existing behavior, requested change, affected areas, and tests or journeys that cover the old behavior; for a bug fix, include the symptom, reproduction, expected and actual behavior
  - Chore: category, current state, desired end state, risk if deferred, compatibility constraints
  - Spike: questions, their indicators, the decisions they inform, and probe kinds
- **Acceptance criteria**: clear, concise, testable outcomes that can fail before the change; prefer Given/When/Then when it reduces ambiguity. Number every criterion in the issue `AC-n` in sequence, and mark it inline `AC-n (new):` or `AC-n (changed):` for every route. A criterion that depends on a state the user reaches through an operation must state that real path, including the state and operation. A canonical fixture may count as the real path when built by the real operation or tied to its output by a passing conformance test beside the fixture; a stored snapshot without that test does not count. The fixture is optional; a journey step may be simpler. Every criterion must be satisfiable by changes in the spec's own repository before merge. Put an outcome that needs another repository's change in that repository's work item. Do not make updating planning records after merge an acceptance criterion. Make a sponsor decision, governing-document rule, or configuration value a criterion only when it is an outcome to verify. When the work retires a feature, file, or command, include a criterion checking for remaining references by the feature's general vocabulary (for example, "installer"), not only its file or symbol names. When a criterion requires a new mechanism (a section, field, row or rule), pin its exact shape and the phrases a check can find, so a command can decide it and a builder has nothing open to elaborate. Leave out open-ended requirements, for example recording with available evidence. Pin only what a check needs: do not design properties that follow from the definition, or choices an approved decision already settles.
- **Sponsor-judged criteria (Feature and Change-set only)**: when an outcome can
  only be judged by the sponsor, end the criterion with
  `— sponsor judgement: <question> — paired with AC-<n>` in place of a deciding
  check. Write a specific question the sponsor can answer at pre-merge review,
  and name a separate criterion whose check decides the part that can be
  automated. The paired criterion must describe that checkable outcome; the
  sponsor-judged criterion must describe how to reach the state being judged.
  The verifier checks the pair and reachability, then records reproduction
  steps at the checked head and leaves the sponsor-judged row
  `pending_sponsor`, never `pass`. The workflow proceeds with pending rows;
  the sponsor judges them at pre-merge review outside the workflow. A verdict
  is not a regression test, so the paired criterion is the lasting guard.
  When the sponsor must check hardware, purchases, push notifications, or a
  physical device, use `— sponsor judgement: <question> — paired with AC-<n> — checked on: <environment>`.
  Name the environment in nonempty text. Use `— checked on:` only on a
  sponsor-judged criterion. The verifier checks only the pair for this form
  and records the exact question and environment with `pending_sponsor` when
  it passes. An unsuccessful pair leaves the row `not_verified`.
- **Regression guards**: put baseline-true behavior that must remain true under `## Regression Guards` directly after `## Acceptance Criteria`. Every guard names the command that decides it. Keep the section for delivery routes even when there are no guards, and write `None` in that case. Spike omits this section.
- **Chore implementation guidance**: record the settled approach, likely areas touched, and constraints the change must keep in `## Implementation Guidance` before `## Open Questions`.
- **Feature evidence plan**: group every criterion by its `AC-n` identifier and state each group's kind of check: rendering test or journey, automated test, assertion or search, or inspection. Name the kind of check, not its test design.
- **Sponsor-judged evidence**: in a Feature evidence plan, identify the paired
  criterion's deciding check and the sponsor-judged criterion's reachability
  check and reproduction steps. For a Change-set, retain that pairing and
  reachability in the acceptance criteria so the delivery workflow can prepare
  the sponsor's review. For a row carrying `— checked on:`, name its sponsor
  environment and the paired check without requiring a verifier reachability check.
- **Feature and change-set evidence statement**: list by `AC-n` the existing tests or journeys each `(changed)` criterion supersedes. A superseded test is an existing test that the change deletes, or whose assertion becomes false for its existing input. An existing test the change edits so that it still holds for its existing input is a modified test, not a superseded one. Do not list modified tests. If none exist, say so and state that a test is added. Write `None` when no criterion is `(changed)`.
- **Open questions**: record every unresolved decision that materially affects implementation in the final `## Open Questions` section. Write `None` when there is no such decision. An item moves to Ready only when its `## Open Questions` section reads `None`.
- **Length**: size the spec to the work it describes. About 1,500 words is
  typical for an average spec, not a limit. A small change needs fewer words,
  and shorter is correct for small work; broad or multi-surface work may need
  more. Never pad a spec to reach a typical length, and never drop material
  scope, acceptance criteria, or evidence to shorten one. Length
  never justifies skipping the pre-save quality gate or deleting
  `## Source and Evidence` or another section the work needs.

Use exactly the selected route template's sections, with no optional sections.
For a confirmed spec set only, add the required `## Contract (normative)`
section immediately after `## Scope` and before the route's Details section.
This is the sole exception to the exact-section rule. A single-repository spec
has no Contract section. Keep `## Open Questions` as the final section.
Do not invent facts that require codebase inspection; mark them as assumptions
and keep all five `## Source and Evidence` bullets.

For a confirmed spec set, generate the shared contract region once and copy that
exact string into every spec. Never regenerate, adapt, or reformat it per repository.
Each generated spec must contain exactly one contract region under that
`## Contract (normative)` heading, delimited by HTML comments alone on their own
lines:

```text
<!-- contract:begin <ID> -->
<shared normative content>
<!-- contract:end <ID> -->
```

- Replace `<ID>` with one shared identifier that names the shared artifact, is
  kebab-case `[a-z0-9-]`, and is identical across the set. The begin and end IDs
  must match.
- Open the region content by stating that it is normative, byte-identical across
  the set, and overrides conflicting text elsewhere in the item. The contract
  region outranks every other section, including summary, scope, acceptance
  criteria, and implementation guidance.
- Pin every element crossing the boundary: names, types, the distinction between
  optional, null, and omitted, string encodings, filename and path patterns,
  ordering, and rejection rules. A named standard alone is not an encoding.
- Include no repository-specific values. If a value legitimately differs by
  repository, state the complete permitted set in the shared region.
- Do not emit an empty contract region. Ask the user to define the shared artifact
  when the contract content is missing or underspecified.

### Step 2: Clarify (bounded)

Before running the quality gate, you may ask clarification questions, bounded as
follows:

- Ask only when the ambiguity is material: without an answer, the saved document
  would be wrong about scope, expected behavior, acceptance criteria, or
  evidence.
- Ask at most three questions, in one batch, and ask that batch at most once per
  save.
- Never ask about non-material ambiguity. Record it as an `Assumptions:` bullet instead.
- In Capture-existing-plan mode the questions must not reopen planning; resolve
  the blocking ambiguity only.

### Step 3: Pre-save quality gate

Before writing any document to disk, run these checks in this order. Each is
either satisfied or converted — never silently skipped:

1. Scope is stated and bounded.
2. At least one explicit non-goal is recorded under `### Out of Scope`.
3. Every acceptance criterion is testable — it names an observable outcome, not
   an intention — and can fail before the change. Move any baseline-true
   criterion or clause to `## Regression Guards`, with the command that checks
   it. Require `AC-n (new):` or `AC-n (changed):` on every criterion, and
   ensure every state-dependent criterion names the real operation that reaches
   the state. When the work retires a
   feature, file, or command, a criterion must check for remaining references
   by the feature's general vocabulary (for example, "installer"), not only
   its file or symbol names.
   For every sponsor-judged criterion, reject an empty or missing question or
   a missing `paired with AC-<n>` reference. Check that the referenced AC exists,
   differs from the sponsor-judged AC, and has an outcome a check can decide.
   Reject sponsor-judged criteria in Chore specs. Reject `— checked on:` on
   other criteria or with an empty environment.
4. `## Source and Evidence` is populated per the content rules above.
5. Every unresolved decision that materially affects implementation is resolved
   through bounded clarification or recorded in `## Open Questions`. Write
   `None` there when none remain, and keep the item out of Ready until then.
6. The route follows the criteria, and the selected template has its exact
   sections. A confirmed spec set has only one additional section:
   `## Contract (normative)` immediately after `## Scope` and before the route's
   Details section; a single-repository spec has
   no Contract section. For Feature, the evidence plan enumerates every `AC-n` and names
   the kind of check. For Feature and Change-set, the evidence statement covers
   every `(changed)` criterion or reads `None`. For Chore, each criterion has
   a deciding command.

7. Every indicator in the hidden-complexity check has one recorded disposition in its required place. For a Spike spec, check instead that every `Q-n` names its indicator or `direct request`, its decision and its probe kind.

A check that cannot be satisfied from available information is converted into an
`Assumptions:` bullet or an `## Open Questions` entry when it is an unresolved
material decision, and the save proceeds. The
gate never expands the document into an implementation plan, a task breakdown, or
a dependency ordering, and it never blocks a save on a non-material gap.

### Step 4: Save the file

Run `date +%Y-%m-%d-%H%M%S` to get the current timestamp. For each target
repository, create `<repository root>/.spec/` if needed, then save its document to
`<repository root>/.spec/<timestamp>-<slug>.md`. A spec set uses the same title, so
identical filenames in different repositories are expected.

Generate `<slug>` from the full spec title by: lowercasing; replacing spaces and punctuation runs with single hyphens; removing characters except `a-z`, `0-9`, `-`; collapsing repeated hyphens; trimming leading/trailing hyphens; truncating to ~50 characters at a word boundary.

### Step 5: Revise an existing spec

A revision applies to a spec document that already exists on disk. Read the
existing file before producing any revised content, then ask the user to choose
one of two outcomes:

- **In-place update** — rewrite the existing file. Preserve `created`, `version`,
  and `supersedes` unchanged. Set `updated` to the current date, `status` to
  `revised`, and `source` to `revision`. Retain the existing
  `## Source and Evidence` content and append new evidence rather than replacing
  it.
- **Superseding save** — write a new file. Its `version` is the prior document's
  `version` plus one. Its `supersedes` is the prior document's bare filename,
  with no directory component. Its `created` is the current date, its `updated`
  equals its `created`, its `status` is `draft`, and its `source` is `revision`.
  Carry the prior document's `## Source and Evidence` content forward. Retain the
  prior file on disk, setting its `status` to `superseded` and its `updated` to
  the current date; never delete the prior file.

A revision changes only source-spec content. It never introduces a patch spec, an
implementation plan, or a task breakdown.

Spec documents saved before this format existed have no frontmatter and no
`## Source and Evidence` section. Do not migrate them and do not reject them on
read. Revising such a document produces a conforming document: supply `created`
from the document's filename timestamp date, treat the prior document as
`version: 1`, and write `None recorded.` for evidence bullets that cannot be
reconstructed.

### Step 6: Verify a spec set

Skip this step for a single-repository spec. Before offering to create any tracking
items for a spec set:

1. Extract the outermost contract marker pair from every generated file. Marker-like
   examples inside fenced code blocks are content, not additional regions.
2. Require exactly one contract region per generated spec, matching begin and end
   IDs, and compare the complete extracted regions byte-for-byte, whitespace
   included.
3. On success, report the shared `<ID>` and a digest of the verified region.
4. On a missing, duplicated, malformed, or mismatched region, report the differing
   specs and stop. Do not create tracking items. Never reconcile or normalize a
   mismatch; reconciling a mismatch is the author's decision.

Verification happens after every spec is written even when the user will decline
tracking items.

### Step 7: Prompt for tracking item creation

After saving a single spec, or after a spec set passes verification, ask the user:

> Spec saved to `<path>`. Would you like to create a tracking item from this spec: GitHub repo issue, GitHub project item, or none?

For a spec set, identify all saved paths and ask once whether to create one tracking
item per target repository. Each tracking item must be created against its target
repository from that repository's spec file. Do not create any tracking item by
default; wait for the user's choice.

Based on their response, run one of:

- **GitHub repo issue**: `gh issue create --title "<spec title>" --body-file <path>`
- **GitHub issue added to a project**: ask for the project title if needed, then run `gh issue create --title "<spec title>" --body-file <path> --project "<project title>"`
- **GitHub project draft item**: ask for the project number and owner if needed, then run `gh project item-create <project-number> --owner <owner> --title "<spec title>" --body "$(cat <path>)"`
- **None / decline**: acknowledge and stop

For a set, attempt each requested creation once. If creation succeeds for only some
repositories, report exactly which succeeded and which failed so the user can
complete the set manually. Do not silently retry.

---

## Route Guidelines

**Feature**: Criteria add behavior, including an addition mixed with changes to existing behavior.

**Change-set**: Criteria change or correct existing behavior, including bug fixes, refinements, and behavior-changing tech debt work.

**Chore**: Settled maintenance such as dependency, documentation, build, or style work whose every criterion is decided by a command.

**Spike**: Approved questions whose knowledge deliverable informs a later spec or decision; use `@spike.md`.

---

## Initial Issue Description

$ARGUMENTS
