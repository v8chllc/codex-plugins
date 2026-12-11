# Feature verification

Apply `workflows/contracts/verification-base.md` for the shared `AC-n` evidence types, reachability, head identity, and result-comment publication. This reference applies those rules to a frozen feature head.

The issue's `AC-n` criteria are the claims. One fresh verifier, independent of the builders and reviewers, works at the frozen full-SHA participating commit map. It follows the Sandbox section of `workflows/contracts/run-state.md`. Resolve the profile's quality commands and compare the baseline and head results. Check each Regression Guard and run the applicable named journeys. Read the current issue criteria and choose independent checks under `workflows/contracts/verification-base.md`. Run each chosen check at its baseline and frozen head and report the disposition and evidence locator. The manager runs no verification command and authors no result text.

For each sponsor-judged `AC-n`, check its paired criterion at the frozen head. With `— checked on:`, a passing pair is sufficient and the verifier performs no reachability check. For other sponsor-judged rows, check reachability and include reproduction steps. Record `pending_sponsor` with the exact question, paired identifier and locator, and `checked on: <environment>` where specified. A pair that does not pass, or an unreachable state where reachability is required, leaves the sponsor row `not_verified` with reason `check could not run here`, citing its paired criterion or state and the evidence attempted. Re-verify it whenever its pair is re-verified.

In every visible feature criterion row, show the criterion's source issue as a
human-readable full `owner/repo#n` beside its local `AC-n`. Two source issues
may each have `AC-1`; keep them as separate visible rows with their respective
source issues. The result marker keeps ordinary local `AC-n` values and has no
new structured row identifier.

## Outcome and repair

`pass` requires every check-decided criterion to be `pass` or `not_verified`,
every sponsor-judged row to be `pending_sponsor`, every guard to hold, and
the quality comparison to pass. Report the reason and attempted check for
each `not_verified` row. A reproduced failure or broken guard returns to the
retained builder and review. If a sponsor-judged row cannot reach
`pending_sponsor`, resolve the paired result or reachability before merge-ready.

Any changed head returns through current-head review and a new freeze before
verification. A documentation change re-verifies affected criteria and their
paired sponsor rows after review. A product-code change receives full applicable
verification. Post each new full result. Reuse an unchanged same-run proof only
under the shared unchanged-proof rule.
