# SPDX-License-Identifier: AGPL-3.0-or-later
import datetime
import subprocess
import tempfile
import unittest
from pathlib import Path

import health

NOW = datetime.datetime(2026, 12, 18, 12, tzinfo=datetime.timezone.utc)


def commit(subject, files, days_ago, body=""):
    date = (NOW - datetime.timedelta(days=days_ago)).isoformat()
    return {"sha": "abc1234", "date": date, "subject": subject, "body": body, "files": files}


def run(name, conclusion="success", event="push", status="completed"):
    return {"name": name, "event": event, "status": status, "conclusion": conclusion,
            "sha": "abc1234", "created": "2026-12-18T03:00:00Z"}


GREEN = [run("ci"), run("web"), run("android", event="schedule")]


class ClassifyTest(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(health.classify(commit("x", ["docs/a.md"], 0, "Scheduled-Task: scout\n")), "scout")
        self.assertEqual(health.classify(commit("ideas", ["ideas/0005-a.md"], 0)), "scout")
        self.assertEqual(health.classify(commit("garden: greybox done", ["games/garden/STATUS.md"], 0)), "advance")
        self.assertIsNone(health.classify(commit("phase-6/08: tool", ["tools/health.py"], 0)))
        self.assertIsNone(health.classify(commit("ideas readme", ["ideas/README.md"], 0)))


class ReportTest(unittest.TestCase):
    def test_healthy(self):
        lines, ok = health.report([commit("garden: step", ["games/g/game.json"], 1)], GREEN, ["g"], 2, "g", NOW)
        self.assertTrue(ok, lines)
        self.assertIn("nightly android: completed success 0.4 days ago", lines)

    def test_stale_advance_only_when_work_waits(self):
        old = [commit("garden: step", ["games/g/game.json"], 5)]
        lines, ok = health.report(old, GREEN, [], 2, "g", NOW)
        self.assertFalse(ok)
        self.assertTrue(any(l.startswith("FAIL no game step") for l in lines))
        self.assertTrue(health.report(old, GREEN, [], 0, "none", NOW)[1])

    def test_red_main(self):
        runs = [run("ci", "failure"), run("ci"), run("web"), run("android", "cancelled"), run("android")]
        lines, ok = health.report([commit("garden: step", ["games/g/x"], 0)], runs, [], 0, "g", NOW)
        self.assertFalse(ok)
        self.assertIn("FAIL ci: failure at abc1234 (push)", lines)
        self.assertIn("ok android: success at abc1234 (push)", lines)
        self.assertIn("nightly android: no scheduled run found", lines)

    def test_offline(self):
        lines, ok = health.report([], None, [], 0, "none", NOW)
        self.assertTrue(ok)
        self.assertIn("CI: skipped (offline)", lines)


class GitTest(unittest.TestCase):
    def test_reads_commits_and_stage_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.run(["git", *a], cwd=root, check=True, capture_output=True)
            git("init", "-q")
            git("config", "user.email", "t@example.com")
            git("config", "user.name", "t")
            game = root / "games" / "g"
            game.mkdir(parents=True)
            (game / "game.json").write_text('{\n  "stage": "brief"\n}\n')
            git("add", "-A")
            git("commit", "-qm", "g: start", "-m", "Scheduled-Task: advance")
            (game / "game.json").write_text('{\n  "stage": "greybox"\n}\n')
            git("commit", "-qam", "g: greybox")
            commits = health.git_commits(root)
            self.assertEqual([c["subject"] for c in commits], ["g: greybox", "g: start"])
            self.assertEqual(commits[1]["files"], ["games/g/game.json"])
            self.assertEqual(health.classify(commits[1]), "advance")
            self.assertEqual(health.stage_changes(root), ["g"])


if __name__ == "__main__":
    unittest.main()
