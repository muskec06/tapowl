# Phase 7 — handoff history

### 08-automation-health — done (81bb17a)
- Has: tools/health.py (classify(commit), git_commits, stage_changes, gh_runs,
  report(commits, runs, advanced, queue, next, now) -> (lines, ok)); exit 1 on red main or
  no game step for 3 days while work waits; tests in tools/test_health.py
- Scheduled prompts (SCHEDULED.md and both tasks) run health.py first and end commits with
  `Scheduled-Task: advance|scout`; nightly Android fired 2026-12-18 and builds verified+ only
- Run: `python3 tools/health.py [--offline]`
