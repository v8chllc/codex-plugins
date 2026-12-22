# Codex Plugins

Codex Plugins is a plugin marketplace for Codex CLI. It packages reusable
skills and agents for Codex CLI workflows.

## Installation

Add the marketplace from GitHub:

```sh
codex plugin marketplace add v8chllc/codex-plugins
```

For local development, add the repository checkout instead:

```sh
codex plugin marketplace add ./codex-plugins
```

Then restart Codex, open `/plugins`, choose **Codex Plugins by V8CH**, and
install the `v8ch` plugin.

Codex leaves three open subagents per session by default. A parallel
`consensus-review` under an orchestrator needs room for a retained builder, a
review agent, and three reviewers, and a run that covers several repositories
can hold one review per repository at once. To allow that, set the subagent
limit to 24 in `~/.codex/config.toml`:

```toml
[agents]
max_concurrent_threads_per_session = 24
```

With a lower limit, `consensus-review` attempts the parallel batch and runs all
three reviewers in `sequential-fallback` if the batch cannot run in parallel:
try role-specific agents one at a time, then isolated inline passes on the
caller's model when delegation cannot run.

## Workflow Skills

The `v8ch` plugin includes `consensus-review`, `post-merge-review`, `remember`,
`recommend` and `spec`, plus these delivery workflows:

- `chore-orchestrate` — mechanically checkable chores.
- `change-set-orchestrate` — changes to existing behavior.
- `feature-orchestrate` — added behavior across participating repositories.
- `spike-orchestrate` — independently checked findings before specification.
- `agent-tooling-review` — skills, agents and tooling review.
- `content-review` — written-content review.
- `supervise` — supervision of another agent’s orchestrated run.

The orchestrators, `supervise` and `post-merge-review` are intended for sandboxed environments only. A sandbox is a workspace set aside for agent runs, with its own checkouts, env files, local services and databases. Runs use all of it without asking, may reset or delete its databases, and put nothing back, so keep nothing there that you need.
Read each skill’s Requirements before invoking it: they require authenticated
GitHub access, coordination issues and a Project board. `supervise` also uses
`.prompts/` and launches managers with permission-bypass flags.

## Repository Layout

- `plugins/` contains Codex CLI plugin-owned assets, grouped by owner or
  organization.
- `plugins/<owner>/agents/` contains agent definitions and supporting prompts
  when a plugin includes agent-facing assets.
- `plugins/<owner>/.codex-plugin/plugin.json` contains the Codex plugin
  manifest.
- `.agents/plugins/marketplace.json` contains the Codex marketplace catalog.
- `plugins/<owner>/skills/<skill-name>/` contains reusable skill packages when a
  plugin includes skill-facing assets.
- `plugins/<owner>/skills/<skill-name>/scripts/` contains helper scripts used by
  skills.
- `tests/` contains Python tests for plugin and skill behavior.

## Development

Use mise as the tool-version manager. Install the pinned Node release first:

```sh
mise install
```

Install the locked Python and Node development dependencies:

```sh
uv sync
npm ci
```

Run the repository quality commands:

```sh
npm run lint:md
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

GitHub Actions runs these checks on pull requests, pushes to `main`, and manual
workflow dispatches. See `CODING_STANDARDS.md` for code style and testing
expectations.
