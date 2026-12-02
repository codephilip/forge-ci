# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Versions before 1.0.0 may change configuration in a minor release; anything that
would break an existing install is called out under **Changed** with the
migration step.

## [Unreleased]

## [0.1.5] - 2026-12-02

### Fixed

- An open run's job list reloads when the run changes. It was loaded once, so a
  job that finished after the run was opened kept a growing yellow "running" bar.

## [0.1.4] - 2026-12-02

### Fixed

- Skipped jobs in a run's job list say "skipped" and are dimmed, instead of a
  "0s" duration that read as if they had run.
- A job log that can't be fetched because GitHub or its log storage is failing
  (5xx, 429, timeout) is tried again on the next poll. It used to be marked
  "unavailable" for good, so jobs finished during a GitHub incident never got
  their test counts.

## [0.1.3] - 2026-12-02

### Fixed

- A run's self-hosted / GitHub badge and the Self-hosted and GitHub tabs count
  only jobs that ran. Skipped jobs (a release gate or deploy that didn't apply)
  reached no runner, but their `ubuntu-latest` label made a fully self-hosted
  run show as "mixed" and appear under both tabs.

## [0.1.2] - 2026-12-02

### Changed

- A run with a job on a runner shows as running: spinning icon and a sweep along
  the row. GitHub keeps such a run "queued" while any other job still waits for a
  runner, so it used to show the still queued dot. Queued runs pulse gently; both
  animations stop under `prefers-reduced-motion`.
- A busy runner whose job Forge can't see (a repository it doesn't watch) says so,
  instead of "waiting for work" next to a busy badge.
- AI cost guards: at most `FORGE_AI_DAILY_MAX` (default 50) billed answers per
  UTC day, counted in the database; answers capped at `FORGE_AI_MAX_TOKENS`
  (default 4000, was 8000); default rate limit 10 per 10 minutes (was 40); each
  call's tokens are logged and summed per day, and `/api/state` reports
  `ai.used_today` / `ai.daily_max`.
- Default model `claude-opus-5-5` (was `claude-opus-5`): same tier, lower price.

### Fixed

- Deregistered repo runners now leave the board. Pruning took the scope from
  the runner key up to the first `/`, so a repo scope (`repo:owner/name`) never
  matched and only org runners were ever removed. A scope with no runners left
  is now emptied too, and runners of a repo or org that is no longer configured
  are dropped. A scope that fails to list (outage, bad token) keeps what was known.

## [0.1.1] - 2026-09-21

### Changed

- The runner strip explains itself: a one-line **Runners** header with the
  machine and runner count and what the cards are, a **Machine** / **Runner**
  tag on each card so the host can't be mistaken for a runner, the scope in
  plain words (`serves owner/repo`, `serves the acme org` instead of
  `repo:owner/repo`, `org:acme`), and a **labels** caption on the chips with a
  tooltip listing every label, including the hidden `self-hosted`, `Linux` and
  `X64`.

### Fixed

- A runner card's AI button could be pushed past the card's edge and clipped
  when a long scope name made the title row too wide.
- On phones the FLAKY badge overflowed its row, and the runs column was a few
  pixels wider than the screen, so the page scrolled sideways.

## [0.1.0] - 2026-09-20

First public release.

### Added

- **Live overview** — jobs in flight with per-step progress and timers, runs
  across every watched repository, and a job timeline per run that marks the
  failing step.
- **Runner fleet** — self-hosted runners (org- and repo-scoped) with idle / busy
  / offline state, current job, 24-hour utilisation, and optional runner-host
  CPU, memory and disk from Prometheus.
- **Testing view** — every test and check suite with pass history, flaky
  detection, and result counts parsed from job logs for vitest, jest, go test,
  eslint and tsc, including the names of failing tests.
- **Cost view** — self-hosted minutes priced at GitHub's per-minute rate, shown
  for the last 7 days.
- **Email alerts** on a workflow's pass → fail transition, on recovery, and when
  a self-hosted runner has been offline past the grace period. Resend or SMTP.
- **AI explainer and chat** (optional, Anthropic API) on any job, run, test suite
  or runner, with the job's steps, parsed results, failure-log excerpt and
  workflow file as context. First explanations are cached per item and state;
  per-IP rate limiting.
- **Install paths** — one-line installer, Docker, Docker Compose, Kubernetes
  manifests, or plain Python with no dependencies.
- **Docs** — configuration reference, how it works, and a self-hosted runner
  guide.

### Known limitations

- No authentication. Run it on a private network or behind an authenticating
  proxy.
- Single instance only (SQLite, one writer).
- GitHub Actions only.
- Test counts come from log summaries; unrecognised runners still show pass/fail
  without counts.

[Unreleased]: https://github.com/codephilip/forge-ci/compare/v0.1.5...HEAD
[0.1.5]: https://github.com/codephilip/forge-ci/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/codephilip/forge-ci/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/codephilip/forge-ci/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/codephilip/forge-ci/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/codephilip/forge-ci/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/codephilip/forge-ci/releases/tag/v0.1.0
