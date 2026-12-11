# Feature result comment

Use `workflows/contracts/verification-base.md` for the common evidence and publication rules; this reference defines the feature layout and outcome fields.

The fresh verifier posts one result comment per affected pull request after running the checks, except for a qualifying unchanged correction under the shared unchanged-proof rule. A correction that changes a Regression Guard outcome or a profile quality command outcome posts a full superseding result, even at the same frozen map with unchanged criterion dispositions. Reuse requires both guard and quality outcomes to remain unchanged. It never delegates evidence writing to the manager. A failing result is posted as well. Each comment carries the complete frozen participating commit map; for a shared criterion, the locator names the one check that exercised the applicable repositories together at those heads.

````markdown
### Feature verification — run <run_id>

**Participating commits:** <sorted owner/repo: full SHA map>
**Outcome:** pass | fail

<!-- orchestration-result
{"run_id":"<run_id>","role":"verifier","kind":"verification","head_sha":"<this pull request full sha>","frozen_commits":{"<owner/repo>":"<full sha>"},"outcome":"pass|fail","criteria":[{"id":"AC-1","disposition":"pass|fail|not_verified|pending_sponsor","question":null}]}
-->
**Supersedes:** <prior result URL, or none>

| Source issue | Criterion | Verdict | Locator |
| --- | --- | --- | --- |
| `<owner/repo#n>` | AC-1 | pass \| fail \| not_verified \| pending_sponsor | <one-line test and output or journey step> |

**Pending sponsor judgement:** <every `pending_sponsor` AC-n and its exact question, passing paired criterion and locator. For a row carrying `— checked on:`, include `checked on: <environment>`. For other rows, include reachability evidence and reproduction steps at the frozen head. If there are no pending rows, write none>
**Regression Guards:** <each guard — command or inspection — held or broken — evidence locator>
**Undecidable criteria:** <source issue and AC-n — reason and attempted check, or none>
**Quality comparison:** <baseline and frozen head results, retry results, and remaining pre-existing failures>

**Failures and reproductions:** <AC-n or guard — reproduction, or none>

<details><summary>Command evidence</summary>

**Full output — <command>**
```text
<complete inspected output>
```

**Excerpt — <command>**
```text
<quoted output before cut>
[… <n> lines omitted]
<quoted output after cut>
```

</details>
````

`pending_sponsor` rows are excluded from the overall outcome. The visible
summary lists each pending question and every `not_verified` row with its
reason and attempted check. Apply the outcome rules in
`references/verification.md`.

Label every quoted block `Full output` or `Excerpt`. Mark every cut, including the beginning or end of a log, with `[… <n> lines omitted]`; count omitted lines exactly. A summary never stands in for output. Include the command, exit status, and enough quoted output to substantiate each locator. If a full output is too long, use a linked append-only comment and cite it from the result. The verifier writes the body to a file, posts with `gh pr comment --body-file`, reads the posted body back, and returns the exact comment URL, outcome, and head map. Return `proof_disposition: posted` for new full results. For a qualifying unchanged correction, return `proof_disposition: unchanged` with the exact existing full result URLs and compared dispositions. A failed post, failed lookup, invalid result or failed read-back stops `BLOCKED`.

The verifier writes the marker on every result comment, including a failing result. Fill `criteria` from all current-head `AC-n` rows; a `pending_sponsor` row uses its exact question. Show each row's source issue as human-readable `owner/repo#n` beside `AC-n` in the visible criterion table. If `owner/alpha#11` and `owner/beta#22` both define `AC-1`, show two distinct visible rows, one under each source issue, in that table. `head_sha` equals this pull request's entry in `frozen_commits`.

In a corrective run, a row carried forward under the shared run-state contract keeps its earlier disposition, and its evidence is `carried forward from <result URL>`, where the URL is the result whose checks ran. State the same for that repository's Regression Guards and quality commands.
