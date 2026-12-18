# SPDX-License-Identifier: AGPL-3.0-or-later
"""Automation health: is the scheduled pipeline working?

Usage: python3 tools/health.py [--offline]

Reads git history (last 14 days) and, unless --offline, the latest GitHub Actions runs
on main (read-only `gh api`). Reports the last game step (advance) and scout commits,
games whose stage changed in the last 7 days, the latest result of each workflow on
main, the last nightly Android run and the ideas left in the queue. Exits 1 when main
is red, or when work is waiting (`registry.py next` is not "none") and no game step
was pushed for STALE_DAYS days.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

import ideas
import registry

ROOT = Path(__file__).resolve().parent.parent
STALE_DAYS = 3
WORKFLOWS = ("ci", "web", "android")
SEP = "\x1e"
TRAILER = re.compile(r"^Scheduled-Task:\s*(advance|scout)\s*$", re.M)
GAME_SUBJECT = re.compile(r"^[a-z][a-z0-9-]{1,31}: ")
STAGE_LINE = re.compile(r'^[+-]\s*"stage":', re.M)


def classify(commit):
    """'advance', 'scout' or None for a commit {subject, body, files}."""
    found = TRAILER.search(commit["body"])
    if found:
        return found.group(1)
    files = commit["files"]
    if files and all(f.startswith("ideas/") for f in files) and any(
            re.match(r"ideas/\d{4}-", f) for f in files):
        return "scout"
    if files and all(f.startswith("games/") for f in files) and GAME_SUBJECT.match(commit["subject"]):
        return "advance"
    return None


def git_commits(root=ROOT, days=14):
    """Commits on HEAD of the last `days` days, newest first."""
    out = subprocess.run(
        ["git", "log", f"--since={days}.days", f"--format={SEP}%H%n%cI%n%s%n%b%x00", "--name-only"],
        cwd=root, capture_output=True, text=True, check=True).stdout
    commits = []
    for chunk in out.split(SEP)[1:]:
        head, _, names = chunk.partition("\x00")
        lines = head.split("\n")
        commits.append({"sha": lines[0][:7], "date": lines[1], "subject": lines[2],
                        "body": "\n".join(lines[3:]),
                        "files": [n for n in names.split("\n") if n.strip()]})
    return commits


def stage_changes(root=ROOT, days=7):
    """Game ids whose game.json stage line changed in the last `days` days."""
    out = subprocess.run(["git", "log", f"--since={days}.days", "-p", "--format=", "--",
                          "games/*/game.json"], cwd=root, capture_output=True, text=True,
                         check=True).stdout
    ids = set()
    current = None
    for line in out.split("\n"):
        found = re.match(r"^\+\+\+ b/games/([^/]+)/game\.json", line)
        if found:
            current = found.group(1)
        elif current and STAGE_LINE.match(line):
            ids.add(current)
    return sorted(ids)


def gh_runs():
    """Latest workflow runs on main (newest first) as dicts."""
    out = subprocess.run(["gh", "api", "repos/muskec06/tapowl/actions/runs?branch=main&per_page=60"],
                         capture_output=True, text=True, check=True).stdout
    return [{"name": r["name"], "event": r["event"], "status": r["status"],
             "conclusion": r["conclusion"], "sha": r["head_sha"][:7], "created": r["created_at"]}
            for r in json.loads(out)["workflow_runs"]]


def _age_days(iso, now):
    then = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (now - then).total_seconds() / 86400


def report(commits, runs, advanced, queue, next_item, now):
    """(lines, ok) from collected data; runs is None when offline."""
    lines, ok = [], True
    last = {}
    for commit in commits:
        kind = classify(commit)
        if kind and kind not in last:
            last[kind] = commit
    for kind in ("advance", "scout"):
        commit = last.get(kind)
        if commit:
            age = _age_days(commit["date"], now)
            lines.append(f"last {kind}: {commit['sha']} {age:.1f} days ago — {commit['subject'][:60]}")
        else:
            lines.append(f"last {kind}: none in the last 14 days")
    waiting = next_item != "none"
    stale = "advance" not in last or _age_days(last["advance"]["date"], now) > STALE_DAYS
    if waiting and stale:
        ok = False
        lines.append(f"FAIL no game step for {STALE_DAYS}+ days while work waits ({next_item})")
    lines.append(f"games advanced (7 days): {', '.join(advanced) or 'none'}")
    lines.append(f"ideas in queue: {queue}; next: {next_item}")
    if runs is None:
        lines.append("CI: skipped (offline)")
        return lines, ok
    for name in WORKFLOWS:
        done = [r for r in runs if r["name"] == name and r["status"] == "completed"
                and r["conclusion"] != "cancelled"]
        if not done:
            lines.append(f"{name}: no completed run on main")
            continue
        run = done[0]
        if run["conclusion"] != "success":
            ok = False
        lines.append(f"{'FAIL' if run['conclusion'] != 'success' else 'ok'} {name}: "
                     f"{run['conclusion']} at {run['sha']} ({run['event']})")
    nightly = [r for r in runs if r["name"] == "android" and r["event"] == "schedule"]
    if nightly:
        run = nightly[0]
        lines.append(f"nightly android: {run['status']} {run['conclusion'] or ''} "
                     f"{_age_days(run['created'], now):.1f} days ago".rstrip())
    else:
        lines.append("nightly android: no scheduled run found")
    return lines, ok


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--offline", action="store_true", help="skip the GitHub API")
    args = parser.parse_args(argv)
    now = datetime.datetime.now(datetime.timezone.utc)
    try:
        commits = git_commits()
        advanced = stage_changes()
        runs = None if args.offline else gh_runs()
    except (subprocess.CalledProcessError, OSError, ValueError, KeyError) as exc:
        print(f"health: cannot read history or runs: {exc}", file=sys.stderr)
        return 1
    queue = len(ideas.idea_files())
    next_item = registry.pick_next(registry.load_games(), registry.list_ideas())
    lines, ok = report(commits, runs, advanced, queue, next_item, now)
    print("\n".join(lines))
    print("PASS health" if ok else "FAIL health")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
