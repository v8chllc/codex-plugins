# Chore check agent final-head check

At each pull request's current head, follow the Sandbox section of `workflows/contracts/run-state.md` and check out that exact commit, detached, in the repository's own checkout. Record its full SHA and check that `git status --porcelain` is empty before and after running checks. Run one concrete command per acceptance criterion and check every Regression Guard at the head. Run the independent baseline and head quality comparison in the shared Baseline quality contract. Each criterion command must decide its row at this head. Quote enough actual output to support the result. Reserve `not_verified` for an unavailable criterion or guard check. If any criterion cannot be decided this way, stop `NOT_APPLICABLE` with `abandoned_mid_run` and name `change-set-orchestrate`.

Post one full comment per pull request from a body file with `--body-file` and read it back. A changed head invalidates the table, including a documentation-only head. Do not take the PR out of draft until all rows pass and review and required gates cover the same SHA.

```markdown
### Chore final-head check — run <run_id>

**Head:** <full SHA>

<!-- orchestration-result
{"run_id":"<run_id>","role":"check_agent","kind":"check","head_sha":"<full SHA>","outcome":"pass|fail","criteria":[{"id":"AC-1","disposition":"pass|fail|not_verified","question":null}]}
-->
**Worktree:** clean before and after checks

| Item | Command | Result | Output |
| --- | --- | --- | --- |
| AC-1 | `<exact command>` | pass/fail/not_verified | <labelled fenced output block below> |
| Guard: <name> | <command or other deciding check> | pass/fail/not_verified | <labelled fenced output block below> |
| Quality: <name> | `<exact command>` | pass/fail | <labelled fenced output block below> |

<details><summary>Output</summary>

**AC-1:** <command, exit status and inspected output in one fence>

**Guard: <name>:** <command, exit status and inspected output in one fence>

**Quality: <name>:** <command, exit status and inspected output in one fence>

</details>
```

Include every applicable criterion, guard and quality command, even when there are no guards. The check agent owns the table and its comment; the builder's earlier test report does not substitute for it. The manager links the returned comment URL from the coordination record and reads the posted body back. A failed post or read-back stops `BLOCKED`; the manager never posts substitute evidence.

Label each quoted output block `Full output` or `Excerpt`, as the change-set verifier's `references/verification-comment.md` does. Mark every cut, including a cut at the beginning or end, with `[… <n> lines omitted]` and the exact count. Put the command and exit status in the same fence as the inspected output. Use a fence longer than any run of backticks or tildes inside it.

The check agent writes the marker on its full final-head table. Fill `criteria` from every `AC-n` row, excluding guards and quality commands. Set `outcome` to `pass` only when every criterion, Regression Guard, and the profile quality comparison passes; otherwise set `fail`. A quality row passes when the commands complete and no new failure persists. Report any pre-existing failures in its output and in the return to the manager. If a baseline or head quality command cannot complete after the applicable setup or retry, mark the row `fail`. Name the exact command and affected checkout, quote the inspected diagnostics, and route the quality failure to `QUALITY_FAILURES`.
