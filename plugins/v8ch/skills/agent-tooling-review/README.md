# Agent Tooling Review

Invoke `agent-tooling-review` with a GitHub PR URL or number. State the intended behavior when it is not evident from the change. A PR reference, clean checkout and local `HEAD` matching the PR head are required. Startup failures post nothing. The reviewer reports defects and coverage limits in one PR comment.

Set `review_capability: agent-tooling-review` to use it in `change-set-orchestrate`, `feature-orchestrate`, or `chore-orchestrate`. Each workflow manager follows the shared `workflows/contracts/agent-tooling-review-loop.md` at the plugin root for the bounded review/fix/re-review loop, and its retained builder makes fixes. Reports use severity-derived `clean`, `passing` or `failing` status; there is no score. Standalone invocation still performs one review. The entry document loads only the reference guides relevant to the changed artifacts.

## Requirements

- `git` and authenticated `gh`, with access to the repository and permission to post pull request comments.
- A clean checkout matching the PR's full head SHA.
- Checks run in the sandbox under the Sandbox section of `workflows/contracts/run-state.md`, without separate environment authorization.
