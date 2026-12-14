# SPDX-License-Identifier: AGPL-3.0-or-later
"""Play a web export in a headless browser from a plan made by the game itself.

Usage: python3 tools/web_play.py <id> [--dir EXPORT_DIR | --url URL] [--out DIR] [--scale N]
--url plays a published demo (e.g. the GitHub Pages link) instead of a local export.
The game's tests/web_plan.gd prints `PLAN {"steps": [...]}`: each step is
{"tap": [x, y], "wait": ms} (a touch), {"wait": ms} or {"shot": name}, in CSS pixels of a 390x844
phone. Screenshots go to DIR/<name>.png; exit code 1 on browser errors.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import export_web
import godot
import shot

ROOT = Path(__file__).resolve().parent.parent
PLAN_SCRIPT = "tests/web_plan.gd"
NODE_SCRIPT = r"""
const { chromium } = require('playwright');
const fs = require('fs');
const [url, planFile, outDir, scale, w, h] = process.argv.slice(1);
const plan = JSON.parse(fs.readFileSync(planFile, 'utf8'));
(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  // Taps are touches, as on a phone: Godot then sends a touch and an emulated mouse click.
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +scale,
                                       hasTouch: true });
  const errors = [];
  const shots = [];
  const marks = [];
  page.on('console', m => {
    if (m.type() === 'error') errors.push(m.text());
    else if (m.text().startsWith('TAPOWL ')) marks.push(m.text());
  });
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => {
    const s = document.getElementById('status');
    return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden';
  }, null, { timeout: 90000 });
  await page.waitForTimeout(2000);
  for (const step of plan.steps) {
    if (step.tap) await page.touchscreen.tap(step.tap[0], step.tap[1]);
    if (step.wait) await page.waitForTimeout(step.wait);
    if (step.shot) {
      const path = outDir + '/' + step.shot + '.png';
      await page.screenshot({ path });
      shots.push(path);
    }
  }
  await browser.close();
  console.log(JSON.stringify({ started: true, errors, shots, marks }));
})().catch(e => { console.log(JSON.stringify({ started: false, errors: [String(e)], shots: [], marks: [] })); process.exit(1); });
"""


class PlayError(Exception):
    pass


def parse_plan(text):
    """Return the plan dict from the PLAN line of a godot run."""
    for line in text.splitlines():
        if line.startswith("PLAN "):
            plan = json.loads(line[len("PLAN "):])
            for step in plan.get("steps", []):
                if not set(step) <= {"tap", "wait", "shot"} or not step:
                    raise PlayError(f"bad step {step}")
            return plan
    raise PlayError("no PLAN line")


def make_plan(game_id, root=ROOT, timeout=300, phone=None):
    """Plan from the game's tests/web_plan.gd; phone=(w, h) asks for another CSS size."""
    game = Path(root) / "games" / game_id
    if not (game / PLAN_SCRIPT).exists():
        raise PlayError(f"{game_id} has no {PLAN_SCRIPT}")
    project = game / "project"
    godot.run(["--import"], project, timeout=timeout)
    args = ["--script", str(game / PLAN_SCRIPT)]
    if phone:
        args += ["--", "--phone", f"{phone[0]}x{phone[1]}"]
    code, text = godot.run(args, project, timeout=timeout)
    errors = godot.error_lines(text)
    if code != 0 or errors:
        raise PlayError(f"plan failed (code {code}): {errors[:3]}")
    plan = parse_plan(text)
    if phone and [round(v) for v in plan.get("phone", [])] != list(phone):
        raise PlayError(f"{PLAN_SCRIPT} ignores --phone; update it from the template")
    return plan


def problems(result, plan):
    """Why a run failed: not started, browser errors, or a plan with moves not won."""
    out = []
    if not result.get("started"):
        out.append("game did not start")
    out += [f"browser error: {e}" for e in result.get("errors", [])[:3]]
    if plan.get("moves") and not any(m.startswith("TAPOWL won") for m in result.get("marks", [])):
        out.append(f"level {plan.get('level', 1)} was not won (marks: {result.get('marks', [])})")
    return out


def page_url(base):
    """Index page URL of a published demo folder or page."""
    return base if base.endswith(".html") else base.rstrip("/") + "/index.html"


def play(export_dir, plan, out_dir, scale=1, viewport=shot.VIEWPORT, url=None):
    """Run the plan against export_dir/index.html (or url); return {started, errors, shots}."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan_file = out_dir / "plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    server = None
    if url is None:
        server, port = shot.serve(export_dir)
        url = f"http://127.0.0.1:{port}/index.html"
    try:
        proc = subprocess.run(
            ["node", "-e", NODE_SCRIPT, page_url(url), str(plan_file),
             str(out_dir), str(scale), str(viewport[0]), str(viewport[1])],
            capture_output=True, text=True, timeout=600)
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
    lines = [l for l in proc.stdout.splitlines() if l.startswith("{")]
    if not lines:
        raise PlayError(f"browser failed: {proc.stderr.strip()[-300:]}")
    return json.loads(lines[-1])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--dir", help="existing web export (default: export now)")
    where.add_argument("--url", help="published demo URL, e.g. https://<user>.github.io/<repo>/<id>/")
    parser.add_argument("--out", help="screenshot folder (default build/logs/web_play)")
    parser.add_argument("--scale", type=int, default=1)
    args = parser.parse_args(argv)
    game = ROOT / "games" / args.id
    try:
        plan = make_plan(args.id)
        if args.url:
            export_dir = None
        else:
            export_dir = Path(args.dir) if args.dir else Path(export_web.export(args.id)["out"])
        out = Path(args.out) if args.out else game / "build" / "logs" / "web_play"
        result = play(export_dir, plan, out, scale=args.scale, url=args.url)
    except (PlayError, export_web.ExportError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({**result, "moves": plan.get("moves")}))
    for problem in problems(result, plan):
        print(f"error: {problem}", file=sys.stderr)
    return 1 if problems(result, plan) else 0


if __name__ == "__main__":
    sys.exit(main())
