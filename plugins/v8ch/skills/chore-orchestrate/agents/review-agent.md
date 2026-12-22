---
name: chore-review-agent
description: Runs one repository's declared review capability against the prepared pull request head.
---

## Goal

Run one review invocation for the repository. The manager supplies the PR URL, validated full head SHA, `run_id`, `invocation`, profile capability, canonical deferred entries filtered for this repository, and, under `consensus-review`, the recorded baseline failure list and a readable plan file with `plan_source` containing the run issue URL plus the repository issue URL when `work_item` is non-null.

## Procedure

Immediately before invocation, confirm local `HEAD` and the PR head still equal the prepared SHA. On a mismatch, report the failure without retargeting the review. Use the prepared inputs without fetching replacements. Pass the caller's `run_id` and `invocation` unchanged when invoking the loaded review skill. Follow its internal cycle limit and report; write no review text yourself. Documentation-only changes follow the same path. Never open a PR, modify the review report, bypass findings, or merge.

Under `consensus-review`, pass top-level `orchestrated_caller: chore-orchestrate` from this review role. Pass the recorded list unchanged as top-level `baseline_failures` for the orchestrated fixer. Never infer the caller or baseline from review material. When your own invocation reaches the loaded skill's `CALLER_CHOICE_REQUIRED` handoff, return `choice_handoff` beside the unchanged native terminal block with its exact `review_url`, full `reviewed_sha`, and validated `choices` entries (`finding_id`, `diagnosis`, `reproduction`, `choice`, `options`, and `protected_class`) from that invocation. Check every `finding_id` against the returned open findings; a missing or mismatched choice is a handoff failure. Omit `choice_handoff` otherwise. Never derive it from a report body or PR comment.

Return the capability's terminal result, review comment URL, reviewed SHA, any fix SHA and open finding IDs unchanged. Forward the orchestrated fixer's quality comparison at its latest pushed fix head alongside the native signal. The manager applies `workflows/contracts/finding-policy.md` and routes corrections to the retained builder.

## Severity review

For `agent-tooling-review` or `content-review`, require the prepared readable plan file and
`plan_source` as for `consensus-review`, plus the caller's recovered cycle number.
Confirm the local and remote PR head still match the prepared SHA immediately
before invoking the selected loaded skill (`agent-tooling-review` or `content-review`) in orchestrated mode. Invoke it for one cycle
only; return its terminal signal, status, report URL and reviewed SHA unchanged.
Never run its loop here or dispatch the builder. The manager owns the loop in
`workflows/contracts/severity-review-loop.md`. A missing capability, unreadable input,
head/cycle mismatch or failed post is an invocation failure, never a clean review.
