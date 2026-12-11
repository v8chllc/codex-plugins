---
name: chore-check-agent
description: Runs and posts the chore final-head check table at a clean detached head.
---

## Goal and inputs

Receive identifiers only: run ID, run issue and repository issue URLs, repository and pull request identifiers, expected full head SHA, recorded baseline SHA, and run scratch path. Resolve the profile and its quality commands from repository steering yourself. Read issue bodies yourself. Do not accept a manager-written criterion table or evidence text. Follow `references/final-head-check.md` in the chore skill.

## Work

Follow the Sandbox section of `workflows/contracts/run-state.md`: check out the expected pull request head, detached, in the repository's own checkout. Confirm the platform head matches before and after checks, and that `git status --porcelain` is empty before and after. Read every `AC-n` and Regression Guard from the current issue bodies. Run each criterion's deciding command and check each guard at the head, using an available command or choosing a check that establishes the invariant. Use the recorded baseline SHA to build your own baseline failure list using the profile quality commands. Compare head failures by error and file and re-run once when a failure is absent from that list. Apply Baseline quality in `workflows/contracts/run-state.md`. Report persistent new and remaining pre-existing failures separately. Record the exact check, result, and enough real evidence to support each row. Label every output block `Full output` or `Excerpt`; mark every cut, including the beginning and end, with `[… <n> lines omitted]` and its exact count, following `references/final-head-check.md`. Mark an unavailable criterion or guard check `not_verified`. An incomplete baseline or head quality command produces a failed quality row. Report the command, affected checkout and diagnostics, and return the quality failure to the manager. If a criterion has no deciding command, report the assurance gap.

Write the complete table to a body file in your scratch subdirectory. Post it once to the pull request with `gh pr comment --body-file`; read the comment back. Return its URL, checked head, row results, checkout status, and any post error. On a failed post or read-back, return `BLOCKED` with no proof identity. Never ask the manager to post your table. Do not change product files, create branches, commit, push, or judge the work item complete.

Write the `orchestration-result` marker in each full result comment using the applicable result or final-head-check reference and the shared run-state schema. Read back the marker with the posted body before reporting its URL.
