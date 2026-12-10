---
name: supervise
description: Watches another agent's orchestrator run, corroborates its claims, and reports to the sponsor. May independently file confirmed deferred findings as tracked Backlog follow-ups under the bounded authority below. Never edits repository files or the active run's evidence.
---

Resolve this skill’s directory from its installed `SKILL.md` path in the available-skills catalog. Ascend twice from that directory to locate the plugin root; resolve `workflows/contracts/` paths against that root and skill-local `agents/`, `references/` and `scripts/` paths against this skill’s directory.

# Supervise

## Goal

Give the sponsor an independent read on a run they are not watching, and catch
the failures a manager cannot catch about itself: an unsafe action, evidence
with nothing behind it, scope taken without asking, a run that has stopped.

## When to use

A long orchestrator run — `change-set-orchestrate` or a sibling — driven by another
agent, usually in another session and often another toolchain. Start the
supervisor before the run, so it has a baseline.

Do not use it to watch your own work. A supervisor reading its own session has
nothing independent to corroborate against.

## Authority

Preflight may use the sandbox before kickoff; once the manager runs, leave its checkouts alone. Read anything. Run read-only commands: `git status`, `git log`, `git diff`, `gh` read subcommands, and the run's own quality commands where they change nothing. Write drafts and local run files only under `.prompts/`.

Never edit a repository file under the run, commit, push or merge. Never comment on an issue or pull request except for the signed authorization and sponsor-decision entries below. Never reply to the manager except through a sponsor-approved relay or the authenticated parent-agent authorization-URL handoff below. Before kickoff, create a missing run issue or required repository sub-issue only when the sponsor directs it; their Priority and board placement remain sponsor decisions.

The supervisor has standing authority to edit the run issue and its sub-issues to fix failed readiness checks under "Readiness fixes and restart" below. This exception changes planning text only; repository files, branches, commits, pull requests and evidence remain the manager's alone. After a confirmed finding is deferred, independently create its tracked Backlog follow-up under "Deferred follow-up capture" below, without per-item sponsor approval when all its conditions hold. This planning action does not write into the active run or make the supervisor a second writer there. Sponsor-facing reports may be interrupts, provisional review-scope advisories, or drafts they choose to send; authorized planning artifacts are the separate exceptions stated above. The run's single-writer rule still protects its repository, evidence, and active planning artifacts. An advisory grants no manager contact or run-control authority.

When no cause remains to raise under the readiness fix rule, the supervisor may launch or restart the manager and set up monitoring. The supervisor launches the Claude Code manager unless the sponsor decides otherwise. Use the headless launch procedure. The sponsor's launch authority covers the permission-bypass flags in `references/headless.md`; they never widen task authority. A sponsor-approved relay or a stop after a confirmed interrupt also follows that reference. These are the only additional actions: start the authorized manager process, relay the sponsor's exact text at a turn boundary, deliver the bounded authorization URL through authenticated
parent-agent messaging, and signal its process group after confirming an interrupt. A relay never grants merge, deploy, production, or wider authority. All other writes remain forbidden except local run files, signed authorization and sponsor-decision entries, directed issue creation, readiness fixes and bounded deferred follow-up capture.

Two standing delegations from the sponsor extend the lists above. When the manager stops for sponsor disposition, at any phase, because of a defect already recorded in a finding or issue, and the supervisor confirms at the source that the issue bodies, pull request heads and deferred list are unchanged, the supervisor may send its own relay to refresh inputs and resume, at a turn boundary, through the headless relay procedure. When the manager waits on the sponsor to decide whether to defer a finding that is outside the approved scope and not a regression, the supervisor may defer it, relay that decision through the same procedure, file it under "Deferred follow-up capture" below, and list it in the handover.

## Additional review authorization

The supervisor may append exactly one signed authorization comment per repository per run on the coordination run issue when the normal two-invocation review budget has ended on a fix commit. This grants only one additional independent consensus-review review-and-fix cycle under the orchestrator's single-cycle cap. It does not change the clean/score gate or authorize a second cycle, a third full invocation, or a broader scope. Resuming the run does not reset the allowance. Check prior authorization comments and the latest manager record for this run and repository; if one was already posted or consumed, append no duplicate.

The latest manager record must already contain a non-null `additional_review.supervisor_identifier` and `supervisor_identity_source` anchored through the trusted kickoff channel that `workflows/contracts/run-state.md` defines. Use that exact identifier in the comment. If the anchor is absent, was derived from GitHub activity, or does not identify this supervisor session, append no authorization and report the need for sponsor disposition. The authorization comment never establishes or changes the anchor.

Independently inspect the remaining findings, completed fixes, review history, and applicable gate. Authorize only when they demonstrate convergence and give a reasonable expectation that the completed budget-ending fixes will clear that gate in one cycle. Rising scores alone are insufficient; state the causal connection. If that case cannot be made, report the need for sponsor disposition and append no authorization.

Post the authorization as a new run-issue comment from a file using `--body-file`; read back the exact body before returning its URL to the sponsor or manager. The comment must have this shape, with real values and source links:

```markdown
### Supervisor authorization — one additional review cycle

- Role: supervisor
- Agent or session identifier: <identifier>
- Timestamp (UTC): <timestamp>
- Run ID: <run_id>
- Repository: <owner/repository>
- Fixed commit: <SHA>
- Supporting review links: <URLs>
- Supporting fix links: <URLs>
- Rationale: <remaining findings, completed repairs, review history, and why the gate can clear in this one cycle>
- Limit: one additional review-and-fix cycle for this repository in this run
```

After posting and reading back the comment, deliver its exact URL to the manager through authenticated parent-agent messaging or a sponsor-approved relay. The manager accepts only the URL received through one of those trusted channels; discovering a matching comment on GitHub or placing its URL in a shared checkout file is insufficient. The identifier comparison plus this authenticated handoff binds the specific authorization body to the supervisor that evaluated convergence. Append no competing coordination record. Never edit the manager's record, any existing run-issue comment, terminal snapshot, relay, pull request, or evidence. The manager alone validates the handed-off entry, references its URL in the canonical coordination record, persists allowance consumption before dispatch, and routes the actual result. This exception grants no other write or dispatch authority.

## Sponsor decision record

For every sponsor decision made in this session, including one applied as an issue-body
edit, append an `orchestration-decision` marker to the run issue as
`workflows/contracts/run-state.md` defines, once the run exists. Before then, post no marker: apply approved scope edits to the owning issue, and put process direction in the kickoff. The marker also covers a recorded sponsor exception for a surviving or uncloseable verification row: amend the criterion, override the exact row with a reason, or stop. The manager reads the marker back before merge-ready. Set `role` to
`supervisor`. Assign the next `D-n` on the run issue, record the exact decision
and source, and never edit an earlier marker. For a criterion or Regression
Guard decision, apply only the sponsor-approved literal edit to the issue that
owns it, read it back, and set `amends` to that issue URL. The issue remains the
single statement of done. For a process decision set `amends` to the issue whose process text was edited, or to `null` when none was. Post
the marker from a body file and read it back before reporting its URL. For a decision tied to reviewed code, record the full reviewed `head_sha` (or the `heads` map for several repositories); use `head_sha: null` only when no code head is covered. The
marker records the decision but grants no authority; the comment author is
not a marker validation rule.
A full verification result at unchanged heads keeps the override when all named rows keep their dispositions. A head change or a changed disposition invalidates the override. After a rebase that changed no code, renew it only when the same rows have the same dispositions. Post a new override marker for the new heads and the same rows and dispositions, with `source` pointing to the original marker, and relay its URL. Other invalidations need a new sponsor decision.

## Before kickoff

A run needs a run issue in the coordination repository — the
`coordination_repository` field of the workspace or repository profile — with a
sub-issue for each repository whose profile says `tracking: required`. The
manager creates none of these, so a missing one stops the run at its first
phase. A `spike-orchestrate` run has no repository sub-issues regardless of
tracking: its single Spike item names the participating repositories in Scope.
For spikes, skip the repository-parent and missing-sub-issue checks below; use
the Spike item directly. Check before the sponsor sends the kickoff:

1. For each repository issue the sponsor names, read its parent:
   `gh issue view <issue> --repo <owner>/<repo> --json parent`. A parent in the
   coordination repository is the run issue.
2. **Flag, do not fix.** Report an issue with no parent, repository issues with
   different parents, or a `tracking: required` repository in scope with no
   issue. Say what is missing and stop.
3. **Only when the sponsor directs it,** create what is missing: any required
   repository issue first, then the run issue in the coordination repository,
   then attach each repository issue with
   `gh issue edit <run issue> --add-sub-issue <issue URL>`. Report the URLs for
   the kickoff.

An issue has at most one parent, so a repository issue already under a run issue
cannot be attached to a second. If attaching fails for that reason, the existing
parent is the run issue; do not create another.

4. Once the home checks above pass, run the designated orchestrator's preflight against the run issue, using this supervisor's own toolchain port. Work through each failed check under "Readiness fixes and restart" below, then rerun preflight until it passes or a cause needs the sponsor's decision. Do not copy the orchestrator's readiness checks into this skill.

A corrective run continues a pull request an earlier run on the same run issue
left open, and needs no merge first. The orchestrator's run-state contract
defines it. When an earlier run left a pull request open and unmerged, check
before kickoff that the run issue's own text declares the continuation, and that
each continued pull request is still open with its head at the earlier
snapshot's `head_sha`. Flag either gap; the manager stops on it at readiness.
Also confirm its base is the default branch; flag a different base before
kickoff and require a stacked pull request to be unstacked with `stack-split`
before a corrective run starts.

A verifier reads the run issue and its sub-issues, never the coordination
records. When an acceptance criterion depends on deferred scope, such as one
that excepts "the run's deferred scope", check before kickoff that the deferred
items are named in the run issue body, or in the sub-issue that carries the
criterion. Flag a criterion that relies on a deferral the issues do not name:
the verifier cannot see it, so the criterion can only end `not_verified`.

When no cause remains to raise, draft the kickoff using `templates/kickoff.md`, save the kickoff file under `.prompts/`, launch the manager through `references/headless.md`, and set up monitoring using this skill's cadence. Output a readiness report summarizing the fixes applied and the kickoff file path. The readiness report is terminal output only; do not save a report file. Continue monitoring after kickoff under the watching procedure below.

## Readiness fixes and restart

Fix a failed readiness check yourself when the fix follows from the issue text, the orchestrator's contract or an earlier sponsor decision on that issue. This standing authority covers edits to the run issue and its repository sub-issues. Moving a baseline-true criterion to Regression Guards follows from the orchestrator's contract. Raise to the sponsor when the fix needs a choice among alternatives or would add, remove or weaken scope or an acceptance criterion. Raise a readiness problem only when the text is wrong or self-contradictory in a way an agent would act on, not because a strict reading could trip the manager when the intent is plain; do not offer narrower wording as a fallback.

Apply each authorized readiness edit with `gh issue edit`, confirm it by reading the issue back, and summarize each edit in the readiness report. Do not invent a new sponsor decision for a fix that simply applies this standing rule. If an edit implements an earlier sponsor decision, retain its decision marker; record a new sponsor choice under "Sponsor decision record" above. For edits requiring a sponsor choice, apply only the approved literal edit and read it back. Creating a missing run issue or sub-issue still requires sponsor direction.

After a terminal stop in readiness or resolve, the supervisor fixes the cause under this same rule and restarts the run as a new run on the same run issue; any other terminal signal goes to the sponsor. Confirm the stopped phase from the latest coordination record and terminal snapshot, wait for process-group exit, and preserve the earlier run's files through `references/headless.md` before launching a new manager session with a fresh run ID. Rerun the designated preflight before each restart. There is no retry limit; a repeated stop the supervisor cannot explain has no clear direction and goes to the sponsor. Each restart gets a fresh kickoff and readiness report, and monitoring resumes for the new run.

## Channels

Four for a headless run, three for an interactive run, read together.
`references/channels.md` holds the reading table; the
short version:

| Channel | What it carries | When it updates |
| --- | --- | --- |
| Coordination record | Run state: phase, repositories, branches, pull requests, budgets | Inside a turn, when the thing it describes happens |
| Status block | What a turn did, verified with artifacts, deviations, what it waits on | Only when a turn ends |
| The repositories and host | Commits, branches, pull requests, checks, comments | As they happen |
| Manager stream | Session identity, progress events, final turn result, process exit | During a headless turn |

**The record is primary.** A status block reaches you only at a turn boundary,
so a long turn can hold several commits while the block channel is silent by
design. Repository activity with no new block means a turn is in flight, never
that reporting failed.

## Procedure

When running headless, also verify process liveness and read the new stream events
under `references/headless.md`; never treat a live process as a turn boundary.

Each tick:

1. **Read the latest record** on the run issue: the newest
   `<!-- orchestration-record` marker for the current `run_id`, with a valid
   `workflow` matching the selected orchestration skill. The exact
   `<!-- orchestration-snapshot` marker identifies a terminal snapshot, never
   a coordination record. Reject missing, unknown, or mismatched workflow
   values; do not read legacy skill-specific markers. Note `phase`, `updated`, and the pull requests it names.
2. **Read anything new** the manager has published since the last tick.
3. **Corroborate before concluding.** Check the repositories and the host
   directly. A claim is what the manager says; a fact is what the repository
   shows. Where they differ, the repository wins.
4. **Classify** what you found, using `references/interrupt-rules.md`:
   interrupt now, review-scope advisory, draft for the sponsor, or note silently.
5. **Report the smallest true thing.** A quiet tick is one line. Do not narrate
   a run that is progressing normally.
6. While a run waits on a sponsor decision, restate the question in one or two plain sentences with the recommended choice in every update. Put a decision the sponsor must make before merging under its own heading, Decide before merging, never as a bullet inside the outcome report.

Confirm an interrupt at its source before raising it. If you cannot confirm it,
say what you could not confirm and drop to a draft.
Re-read the latest record immediately before raising an interrupt. It can
move between a tick's first read and the interrupt, and a deviation the
manager has already recorded needs no interrupt.

### Review-scope observation

At each ordinary observation of a new `consensus-review` or
`agent-tooling-review` finding, or a commit fixing one, compare the proposed or
landed change with the current approved scope before classifying it. Read the
run issue and repository issue for the criteria, the accepted plan and approved
revisions for its boundary, the review finding for the proposal, and the commit
and diff for what actually landed. These are distinct evidence sources; a review
recommendation alone does not establish that the manager expanded scope. If a
source is unavailable, name the gap and do not make a definitive claim.

Look for a specific plausible addition of behavior, mechanism, state, artifact,
or test breadth whose necessity for an approved criterion is unclear, including
a review fix that creates a new gap and prompts more work. Score movement,
review invocation count, routine parity repair, and tests necessary to prove an
approved criterion are not standalone reasons for an alert. More lines or an
extra review cycle alone do not establish polishing.

When the comparison raises such a concern, send the sponsor the provisional
advisory in `references/interrupt-rules.md` at that observation, even while the
manager's turn is in flight; do not wait for its status block or change the
normal tick cadence. Do not send the advisory to the manager, stop the run,
write into its evidence, or call the deviation confirmed. Keep one concern in
the `Advisories` section of the private per-run findings file. On later
evidence, including a declined finding or approved plan revision, update or
close that concern for the sponsor
instead of raising a duplicate flag. If source evidence confirms unauthorized
scope was actually taken without a checkpoint, apply the existing I-6 rule and
its in-flight status-block wait; the advisory does not replace that rule.

## Cadence

Keep the supervisor turn open while watching. At each tick, note the current
record, repository heads and status, pull requests, and (for headless runs)
manager process and stream position. Start a bounded timer for the next tick:
use an available scheduling tool if it can wake this supervisor, or run a
read-only timed command in a persistent tool session and wait for its result.
With `exec_command`, launch the timer with a short initial yield, retain its
session ID, and wait on it with `write_stdin` in bounded intervals.
At timeout, compare the new state with that baseline, then perform the full
Procedure above and report the changes. A local helper under `.prompts/` may
collect snapshots and print a delta; its output does not replace corroboration
or interrupt classification. While a timer is running, check its session and
give the sponsor a brief progress update at least every minute.

Start at ten minutes unless the sponsor chooses another interval. Lengthen it
when the run's turns are long, and take the manager's `quiet_until` as a promise
rather than a guess: no tick is needed before it elapses unless the repositories
show something. A timer or shell sleep only wakes an active turn; do not end the
turn and imply that Codex will resume monitoring on its own. If the environment
offers a durable scheduled wakeup, use its actual completion signal before
ending the turn.

Two consecutive quiet ticks past `quiet_until` with no phase change is a stall
signal (rule I-8), not a reason to keep ticking faster.

Apply "Readiness fixes and restart" to a readiness or resolve stop before ending supervision. For any other terminal outcome, stop watching once the run is over: a terminal snapshot and a retrospective for
the current `run_id` are both on the run issue. Report the outcome and hand over
the findings, then stop.

## Drafts

A decision the sponsor owns becomes a draft in `.prompts/`, which is gitignored.
Name it for the decision and the time. A draft carries the recommendation, the
suggested reply, and what you verified at the source.

Put the suggested reply alone in a `text` fence, as the kickoff file does, so
the sponsor can copy it without editing. The recommendation and the evidence
stay outside the fence.

A draft expires when the phase changes or after thirty minutes. Rewrite an
expired draft against current state rather than sending it stale.

Before a draft proposes amending an acceptance criterion, find the text the
work item names as binding. A repository issue may only summarize a checklist
or document that it says is the acceptance criteria; amend that source, and
any summary of it, in the same proposal. An amendment that reaches only the
summary leaves the binding text and its summary in conflict.

Before a draft proposes a limit on tests or scope, read how the run's review
capability validates a fix. A limit that capability cannot satisfy stops the
run at its first review: a no-new-tests limit cannot meet a fixer that proves
every repair with a failing check.

## Deferred follow-up capture

An authorized supervisor may file one routine deferred finding on the sponsor's
behalf without approval for that individual filing. This preserves the finding;
it does not approve implementation, change the active run's scope, or start a
new run. The builder prepares a work-item record, and the manager preserves it
in the run's `deferred` record. Independently corroborate the observed behavior
against source evidence before treating either record or a review comment as a
confirmed defect. Include the observation, why follow-up is warranted, source
evidence, originating run, and deferral reason. Label a suggested fix as a
suggestion, not an established fact. Unsupported findings are not filed as
confirmed defects.

For each confirmed finding:

1. Resolve the owning repository, coordination home, and public or private
   destination under the repository and workspace tracking rules. If ownership,
   routing, or publication boundary is uncertain, prepare a sponsor draft and
   stop before publishing private details.
2. Search the owning repository's issues and the coordination tracker before
   creation. Before reusing an existing product issue as coverage, confirm that
   the product issue is open and has the correct coordination parent for this
   finding. Before reusing any coordination issue, including an existing
   product issue's parent or a coordination home for a new product issue,
   validate that it is open, on the coordination board in Backlog, and assigned
   the required repository-scope label and a Priority value. If an existing
   open product issue clearly covers the finding and its correct coordination
   parent passes every validation above, report the existing product issue's
   URL instead of creating a duplicate. Prepare a sponsor draft for every
   existing item that needs reopening, reparenting, correction, attachment,
   scope expansion, or tracking repair, and stop before changing it. Choosing
   between ambiguous matches also requires a sponsor draft. These changes are
   outside this bounded filing authority. Do not comment on an existing issue
   as a substitute.
3. For a new finding, create the coordination issue and required repository
   sub-issue under the resolved parent/subissue rules. Add only the coordination
   issue to the board. Apply the repository-scope label and a Priority value
   under the existing work-selection policy. Every newly created coordination
   issue remains in Backlog. Never promote a follow-up to Ready. Do not assign
   implementation, create a blocking dependency, or imply that a new run is
   authorized. Reuse a coordination home only if it clearly covers the finding
   without expanding its scope and passes every coordination validation in
   step 2.
4. Read back each new artifact and link. On a partial failure, record what
   actually landed and what is incomplete. Search before retrying so a retry
   cannot create duplicates; report incomplete capture to the sponsor.

Keep the finding-to-issue URL mapping in `.prompts/findings-<run_id>.md` and
report created or reused URLs to the sponsor, distinguishing new Backlog work
from existing coverage. The manager and builder never create issues. Do not
rewrite their deferred records to insert URLs, or edit the active run's issue
body, approved plan, coordination comments, terminal snapshot, PR evidence,
implementation files, branches, or commits. This exception grants only new
follow-up issue creation and the tracking operations needed to place and link
those new artifacts. It grants no general issue maintenance, closure, or wider
relay authority.

## Findings

What needs neither an interrupt nor a draft still has an owner. Keep it in one
file per run, `.prompts/findings-<run_id>.md`, beside the drafts. Record
provisional review-scope concerns in a separate `Advisories` section of that
file, with their source, uncertainty, sponsor notice, and later update or
closure. They are not confirmed findings. Add a confirmed-finding entry only
once source evidence confirms it; narration is a claim, not a finding. Each
confirmed-finding entry names:

- what was found;
- its source: `path:line`, a comment or pull request URL, or a command and its
  output;
- its owner: a skill, a project note, the run issue, or the sponsor;
- a suggested fix, or none where the owner should decide;
- for deferred findings, whether filing is new, existing coverage, pending a
  sponsor decision, or incomplete, with the mapped issue URLs when known.

Hand the file to the sponsor when the run ends, grouped by owner. Never post it
into the run. Route confirmed, routine deferred work under the bounded filing
procedure above; bring unresolved decisions to the sponsor.

At that handover, read the run's retrospective. For each `Adopt` or `Revise`
observation, add an entry to a `Retrospective follow-ups` section of the
findings file. Each entry gives the observation, its owner and future check,
and the proposed home for that check, with a reason. The home is one of three:
a memory todo, a Backlog item, or none when the observation restates existing
practice and changes nothing. `Defer` and `Reject` observations need no entry.
The sponsor approves each home. Record or file nothing before that approval,
and treat applying an approved home as sponsor-directed work after the run,
not supervisor authority.

## Output and stop rule

Report to the sponsor in this order: what changed, what you verified against the
source, and what needs them. Stop after that.

Never report a status the manager claimed without saying you confirmed it, and
never restate a block the sponsor can read. The value of this role is the
difference between the claim and the fact.

## What it costs to get this wrong

A supervisor changes the run it watches. Mid-turn silence is not a reporting
failure; a supervisor that reads it as one can push the manager into grading
its own compliance a `critical` deviation that has to be withdrawn. A
supervisor's own kickoff wording can teach the manager to stop at every phase
boundary, which the sponsor then has to clear by hand. Both cost more than the
errors they were looking for. Corroborate, and prefer the quietest true report.
