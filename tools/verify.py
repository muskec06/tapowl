# SPDX-License-Identifier: AGPL-3.0-or-later
"""Run quality gates for one game (docs/PROJECT.md section 5).

Usage: python3 tools/verify.py <id> [--only a,b | --stage] [--record]

Prints one line per gate: `PASS|FAIL <gate> <id> <reason>`; exit 1 on any failure.
Details go to build/logs/verify-<id>.log. --stage runs the gates required to leave
the game's current stage; --record stores the results in game.json "gates".
"""

import argparse
import json
import re
import sys
from pathlib import Path

import assets
import feel
import playconsole
import privacy
import font
import godot
import kit_sync
import manifest
import playtest
import review
import style
import size
import store

ROOT = Path(__file__).resolve().parent.parent
SIZE_LIMIT = 5 * 1024 * 1024  # D-014
SKIP_DIRS = {".godot", "build", "dist", "__pycache__"}
TR_CALL = re.compile(r"""\btr\(\s*"([^"]+)"\s*\)""")
PLACEHOLDER = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[sdifxXc]|\{[a-z_0-9]*\}")
MEASURE_SCRIPT = "res://addons/tapowl_kit/bridge/i18n_measure.gd"
PO_ENTRY = re.compile(r'^msgid "(.*)"\s*\nmsgstr "(.*)"', re.M)
LAUNCH_ARGS = ["--fixed-fps", "60", "--quit-after", "120"]  # 2 s of game time
KIT_BOOT = 'run/main_scene="res://addons/tapowl_kit/flow/boot.tscn"'
REPLAY_SCRIPT = "res://addons/tapowl_kit/bridge/ads_replay.gd"
MIN_INTERSTITIAL_LEVEL = 5  # PROJECT.md section 8
# Game code must reach ads and purchases only through the kit's public calls.
FORBIDDEN = [
    (re.compile(r"\bAds\.(?!offer_rewarded\b|on_level_end\b|interstitial_block\b"
                r"|rewarded_placements\b)\w+"),
     "Ads: use offer_rewarded/on_level_end"),
    (re.compile(r"\b(Iap|Consent|Analytics)\.provider\b"), "provider used directly"),
    (re.compile(r"\bEngine\.(get|has)_singleton\b"), "native plugin accessed directly"),
    (re.compile(r"admob|mobileads|playbilling|billingclient|applovin|unityads|ironsource",
                re.I), "ad/billing SDK referenced"),
    (re.compile(r"money/(fake_providers|ads|iap)\.gd"), "kit money internals loaded"),
]
UI_DUMP_SCRIPT = "res://addons/tapowl_kit/bridge/ui_dump.gd"
ONBOARDING_SCRIPT = "res://addons/tapowl_kit/bridge/onboarding.gd"
MIN_TOUCH_CSS = 48  # D-024: touch targets >= 48 dp (1 dp = 1 css px at the 390 reference)
MIN_TEXT_CSS = 14  # smallest text role (captions); body text is 16
LARGE_TEXT_CSS = 24  # WCAG large text: contrast 3.0 is enough from here
DEFAULT_DIFFICULTY = {"random_max_win": 0.3, "greedy_min_win": 0.9}

# Gates required to leave each stage (cumulative from greybox on). Brief needs the
# reviewed brief (tools/review.py); polish and later add the UI gates.
_GREYBOX = ["launch", "rules", "solvable", "size"]
_CONTENT = _GREYBOX + ["difficulty", "i18n", "monetization", "assets"]
_POLISH = _CONTENT + ["input", "onboarding", "readability", "feel"]
_VERIFIED = _POLISH + ["store"]
STAGE_GATES = {
    "brief": ["brief", "size"],
    "greybox": _GREYBOX,
    "content": _CONTENT,
    "polish": _POLISH,
    "verified": _VERIFIED,
    "demo": _VERIFIED,
    "release": _VERIFIED,
}


def passed_gates(stage):
    """Gates a game at this stage has already passed (those that let it leave the stage
    before); CI keeps them green while the current stage is still being worked on."""
    index = manifest.STAGES.index(stage)
    return ["size"] if index == 0 else STAGE_GATES[manifest.STAGES[index - 1]]


class Context:
    def __init__(self, game_id, root, log):
        self.id = game_id
        self.root = Path(root)
        self.dir = self.root / "games" / game_id
        self.project = self.dir / "project"
        self.data = manifest.load(self.dir / "game.json")
        self.log = log
        self.imported = False
        self.cache = {}

    def note(self, title, text=""):
        self.log.write(f"=== {title}\n{text}\n")

    def godot(self, args, timeout=120):
        code, text = godot.run(args, project=self.project, timeout=timeout)
        self.note("godot " + " ".join(args), text)
        return code, text

    def playtest(self, bot, level=1, **kw):
        result = playtest.run(self.id, bot, level=level, root=self.root, **kw)
        self.note(f"playtest {bot} level {level} {kw}", json.dumps(result))
        return result

    def levels(self):
        return range(1, self.data["playtest"].get("levels", 1) + 1)

    def difficulty(self):
        return {**DEFAULT_DIFFICULTY, **self.data["playtest"].get("difficulty", {})}


def _needs_godot(gate):
    def wrapped(ctx):
        if not godot.binary_path().exists():
            return False, "Godot not installed (tools/setup_godot.sh)"
        if not ctx.imported:
            code, text = ctx.godot(["--import"], timeout=300)
            if code != 0 or godot.error_lines(text):
                return False, "project import failed"
            ctx.imported = True
        return gate(ctx)
    wrapped.__doc__ = gate.__doc__
    return wrapped


def _first_error(text):
    errors = godot.error_lines(text)
    return errors[0].strip()[:100] if errors else ""


@_needs_godot
def gate_launch(ctx):
    """Main scene starts headless, reaches the first screen, runs 2 s without errors."""
    code, text = ctx.godot(LAUNCH_ARGS)
    error = _first_error(text)
    if code != 0 or error:
        return False, error or f"exit {code}"
    project = (ctx.project / "project.godot").read_text()
    if KIT_BOOT in project:
        screens = re.findall(r"^FLOW (\w+)", text, re.M)
        if not screens:
            return False, "no screen reached (kit flow printed no FLOW line)"
        return True, f"reached {screens[0]}, ran 2 s"
    return True, "main scene ran 2 s"


@_needs_godot
def gate_rules(ctx):
    """Rules tests pass and the same seed gives the same run."""
    tests = sorted((ctx.dir / "tests").glob("test_*.gd"))
    if not tests:
        return False, "no tests/test_*.gd"
    for test in tests:
        code, text = ctx.godot(["--script", str(test)])
        error = _first_error(text)
        if code != 0 or error:
            return False, f"{test.name}: {error or f'exit {code}'}"
    runs = [ctx.playtest("random", seed=ctx.data["playtest"]["seed"]) for _ in range(2)]
    if runs[0] != runs[1]:
        return False, "same seed gave different results"
    return True, f"{len(tests)} test files, deterministic"


@_needs_godot
def gate_solvable(ctx):
    """Greedy bot (stand-in for a solver) wins every episode on every level."""
    total = won = 0
    for level in ctx.levels():
        result = ctx.playtest("greedy", level=level)
        total += result["episodes"]
        won += result["wins"]
        if result["wins"] < result["episodes"]:
            return False, f"greedy lost {result['episodes'] - result['wins']} on level {level}"
    return True, f"greedy won {won}/{total}"


@_needs_godot
def gate_difficulty(ctx):
    """Random rarely wins, greedy usually wins, greedy steps do not drop with level."""
    limits = ctx.difficulty()
    steps = []
    for level in ctx.levels():
        rand, greedy = ctx.playtest("random", level=level), ctx.playtest("greedy", level=level)
        rand_rate = rand["wins"] / rand["episodes"]
        greedy_rate = greedy["wins"] / greedy["episodes"]
        if rand_rate > limits["random_max_win"]:
            return False, (f"random wins {rand_rate:.2f} > {limits['random_max_win']}"
                           f" on level {level}")
        if greedy_rate < limits["greedy_min_win"]:
            return False, (f"greedy wins {greedy_rate:.2f} < {limits['greedy_min_win']}"
                           f" on level {level}")
        steps.append(greedy["avg_steps"])
    if any(b < a for a, b in zip(steps, steps[1:])):
        return False, f"greedy steps drop with level: {steps}"
    return True, f"{len(steps)} levels, greedy steps {steps}"


def read_po(path):
    """Return {msgid: msgstr} for a .po file (single-line entries, header skipped)."""
    return {k: v for k, v in PO_ENTRY.findall(path.read_text(encoding="utf-8")) if k}


def placeholders(text):
    """Sorted placeholders in a string: printf-style (%d, %s, %.1f) and {name}."""
    return sorted(PLACEHOLDER.findall(text.replace("%%", "")))


def gate_i18n(ctx):
    """Keys present and placeholders equal in every locale; the kit font has every glyph;
    no text overflows a phone."""
    folder = ctx.project / "i18n"
    kit_folder = ctx.project / "addons" / "tapowl_kit" / "i18n"
    tables = {}
    for locale in ctx.data["locales"]:
        path = folder / f"{locale}.po"
        if not path.exists():
            return False, f"missing i18n/{locale}.po"
        kit = kit_folder / f"{locale}.po"
        tables[locale] = {**(read_po(kit) if kit.exists() else {}), **read_po(path)}
    used = set()
    for path in ctx.project.rglob("*"):
        if path.suffix in (".gd", ".tscn") and not _skipped(path, ctx.project):
            used.update(TR_CALL.findall(path.read_text(encoding="utf-8")))
    all_keys = used.union(*(t.keys() for t in tables.values()))
    for locale, table in tables.items():
        missing = sorted(k for k in all_keys if not table.get(k))
        if missing:
            ctx.note(f"i18n missing in {locale}", "\n".join(missing))
            return False, f"{locale}: {len(missing)} missing ({', '.join(missing[:3])})"
    first, *others = list(tables)
    for key in sorted(all_keys):
        want = placeholders(tables[first][key])
        for locale in others:
            got = placeholders(tables[locale][key])
            if got != want:
                return False, f"{key}: placeholders {first} {want} != {locale} {got}"
    kit_fonts = ctx.project / "addons" / "tapowl_kit" / "ui" / "fonts"
    if (kit_fonts / "fonts.json").exists():
        points = font.cmap(font.font_path(folder=kit_fonts))
        for locale, table in tables.items():
            gaps = font.missing(table.values(), points)
            if gaps:
                return False, f"{locale}: font lacks {''.join(gaps)}"
    ok, reason = _measure_layout(ctx)
    if not ok:
        return False, reason
    return True, f"{len(all_keys)} keys in {', '.join(tables)}; {reason}"


@_needs_godot
def _measure_layout(ctx):
    """Builds each screen per locale at 390x844 headless and checks text fits."""
    code, text = ctx.godot(["--script", MEASURE_SCRIPT], timeout=300)
    error = _first_error(text)
    if code != 0 or error:
        return False, f"layout check failed: {error or f'exit {code}'}"
    lines = [l for l in text.splitlines() if l.startswith("I18N MEASURE ")]
    if not lines:
        return False, "layout check printed no result"
    result = json.loads(lines[-1][len("I18N MEASURE "):])
    overflows = [l[len("OVERFLOW "):] for l in text.splitlines() if l.startswith("OVERFLOW ")]
    if overflows:
        return False, f"{len(overflows)} overflow: {overflows[0][:90]}"
    return True, f"{result['checked']} texts fit 390x844"


def _skipped(path, base):
    return any(part in SKIP_DIRS for part in path.relative_to(base).parts)


def gate_size(ctx):
    """Committed files stay under the D-014 budget; from stage verified the recorded export
    sizes (game.json "size") must also be within size.BUDGETS (D-038)."""
    total = sum(p.stat().st_size for p in ctx.dir.rglob("*")
                if p.is_file() and not _skipped(p, ctx.dir))
    mb = total / 1024 / 1024
    if total > SIZE_LIMIT:
        return False, f"{mb:.2f} MB > {SIZE_LIMIT / 1024 / 1024:.0f} MB"
    over = size.budget_warnings(ctx.data.get("size", {}))
    if over and manifest.STAGES.index(ctx.data["stage"]) >= manifest.STAGES.index("verified"):
        return False, f"{mb:.2f} MB; over budget: " + "; ".join(over)  # D-038
    return True, f"{mb:.2f} MB" + "".join(f"; warning: {w}" for w in over)


def _scan_money_calls(project):
    for path in sorted(project.rglob("*")):
        if path.suffix not in (".gd", ".tscn") or _skipped(path, project):
            continue
        if "addons" in path.relative_to(project).parts:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            for pattern, why in FORBIDDEN:
                if pattern.search(code):
                    return f"{path.relative_to(project)}:{number} {why}"
    return ""


def check_ad_history(replay, money):
    """Return the first broken placement rule in an ads replay, or ""."""
    rule = money.get("interstitial") or {}
    first = max(int(rule.get("first_level", MIN_INTERSTITIAL_LEVEL)), MIN_INTERSTITIAL_LEVEL)
    every = int(rule.get("every_levels", 1))
    shown = [h for h in replay["history"] if h["kind"] == "interstitial"]
    last = None
    for h in shown:
        if h["level"] < first:
            return f"interstitial at level {h['level']} < {first}"
        if h["payer"] or (replay["bought"] and h["level"] >= replay["buy_at"]):
            return f"interstitial for a payer at level {h['level']}"
        if h["t"] < replay["quiet_seconds"]:
            return f"interstitial in the first minutes ({h['t']} s)"
        if last is not None and h["level"] - last < every:
            return f"interstitials at levels {last} and {h['level']} < every {every}"
        last = h["level"]
    if rule and not shown:
        return "no interstitial shown in 30 levels (rules never allow one)"
    wanted = list(money.get("rewarded", []))
    if sorted(replay["rewards"]) != sorted(wanted):
        return f"rewards {replay['rewards']} != one per accepted offer {wanted}"
    if any(h["kind"] == "rewarded" and h["placement"] not in wanted for h in replay["history"]):
        return "rewarded ad for an unconfigured placement"
    if not replay["unconfigured_refused"]:
        return "offer for an unconfigured placement was not refused"
    return ""


def gate_monetization(ctx):
    """Ads/purchases only through kit calls; runtime config in sync; replay keeps the rules."""
    bad = _scan_money_calls(ctx.project)
    if bad:
        return False, bad
    money = ctx.data["monetization"]
    runtime = ctx.project / "monetization.json"
    if not runtime.exists() or runtime.read_text() != kit_sync.monetization_text(money):
        return False, "project/monetization.json differs from game.json (run kit_sync.py)"
    return _replay_ads(ctx)


@_needs_godot
def _replay_ads(ctx):
    money = ctx.data["monetization"]
    code, text = ctx.godot(["--script", REPLAY_SCRIPT], timeout=300)
    error = _first_error(text)
    if code != 0 or error:
        return False, f"ads replay failed: {error or f'exit {code}'}"
    lines = [l for l in text.splitlines() if l.startswith("ADS REPLAY ")]
    if not lines:
        return False, "ads replay printed no result"
    replay = json.loads(lines[-1][len("ADS REPLAY "):])
    broken = check_ad_history(replay, money)
    if broken:
        return False, broken
    levels = [h["level"] for h in replay["history"] if h["kind"] == "interstitial"]
    return True, f"interstitials at levels {levels}; {len(replay['rewards'])} rewarded ok"


# --- UI gates (input, onboarding, readability) ---------------------------------------

def parse_ui_dump(text):
    """Return ([screen dumps], {screen: [link targets]}) from ui_dump.gd output."""
    screens = [json.loads(l[len("UI "):]) for l in text.splitlines() if l.startswith("UI ")]
    links = {}
    for line in text.splitlines():
        if line.startswith("LINKS "):
            entry = json.loads(line[len("LINKS "):])
            links[entry["screen"]] = entry["targets"]
    return screens, links


def _ui_dump(ctx):
    if "ui_dump" not in ctx.cache:
        code, text = ctx.godot(["--script", UI_DUMP_SCRIPT], timeout=300)
        error = _first_error(text)
        if code != 0 or error:
            raise RuntimeError(f"ui dump failed: {error or f'exit {code}'}")
        ctx.cache["ui_dump"] = parse_ui_dump(text)
    return ctx.cache["ui_dump"]


def _inside(rect, area, slack=1.0):
    x, y, w, h = rect
    ax, ay, aw, ah = area
    return x >= ax - slack and y >= ay - slack and x + w <= ax + aw + slack \
        and y + h <= ay + ah + slack


def _overlap(a, b):
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return w > 1 and h > 1


def input_problems(screens, links):
    """Touch targets too small, off screen or overlapping; screens with no way on."""
    problems = []
    for dump in screens:
        where = f"{dump['locale']} {dump['screen']}"
        full = [0, 0, *dump["size"]]
        active = [c for c in dump["controls"] if c["interactive"] and not c["disabled"]]
        for c in active:
            w, h = c["rect"][2:]
            if w < MIN_TOUCH_CSS - 0.5 or h < MIN_TOUCH_CSS - 0.5:
                problems.append(f"{where} {c['path']} {w:.0f}x{h:.0f} < {MIN_TOUCH_CSS}")
            elif not _inside(c["rect"], full):
                problems.append(f"{where} {c['path']} off screen")
        for i, a in enumerate(active):
            for b in active[i + 1:]:
                nested = b["path"].startswith(a["path"] + "/") or \
                    a["path"].startswith(b["path"] + "/")
                if not nested and _overlap(a["rect"], b["rect"]):
                    problems.append(f"{where} {a['path']} overlaps {b['path']}")
    for screen, targets in links.items():
        if not targets:
            problems.append(f"{screen} is a dead end (no control leads to another screen)")
    return problems


luminance = style.luminance  # WCAG helpers live in tools/style.py
contrast = style.contrast


def readability_problems(screens):
    """Text too small or low contrast; text or targets outside the safe area."""
    problems = []
    for dump in screens:
        where = f"{dump['locale']} {dump['screen']}"
        for c in dump["controls"]:
            text = c.get("text", "").strip()
            if (text or c["interactive"]) and not _inside(c["rect"], dump["safe"]):
                problems.append(f"{where} {c['path']} outside the safe area")
            if not text or c["disabled"]:
                continue
            if c["font_px"] < MIN_TEXT_CSS - 0.05:
                problems.append(f"{where} '{text[:20]}' {c['font_px']} px < {MIN_TEXT_CSS}")
            need = 3.0 if c["font_px"] >= LARGE_TEXT_CSS else 4.5
            ratio = contrast(c["fg"], c["bg"])
            if ratio < need:
                problems.append(f"{where} '{text[:20]}' contrast {ratio:.2f} < {need}")
    return problems


def _ui_gate(ctx, check, label):
    try:
        screens, links = _ui_dump(ctx)
    except RuntimeError as exc:
        return False, str(exc)
    if not screens:
        return False, "ui dump printed no screens"
    problems = check(screens, links)
    if problems:
        ctx.note(label, "\n".join(problems))
        return False, f"{len(problems)} problem(s): {problems[0][:110]}"
    count = sum(len(d["controls"]) for d in screens)
    return True, f"{len(screens)} screen layouts, {count} controls ok"


@_needs_godot
def gate_input(ctx):
    """Touch targets >= 48 dp, on screen, not overlapping; no dead-end screen."""
    return _ui_gate(ctx, input_problems, "input problems")


@_needs_godot
def gate_readability(ctx):
    """Text >= 14 css px, contrast >= 4.5 (3.0 for large text), all inside the safe area."""
    return _ui_gate(ctx, lambda screens, _links: readability_problems(screens),
                    "readability problems")


@_needs_godot
def gate_onboarding(ctx):
    """A bot pressing only what the on-screen hint points at wins level 1."""
    code, text = ctx.godot(["--script", ONBOARDING_SCRIPT], timeout=300)
    error = _first_error(text)
    if code != 0 or error:
        return False, f"onboarding run failed: {error or f'exit {code}'}"
    lines = [l for l in text.splitlines() if l.startswith("ONBOARDING ")]
    if not lines:
        return False, "onboarding run printed no result"
    report = json.loads(lines[-1][len("ONBOARDING "):])
    if not (report["finished"] and report["won"]):
        return False, report["reason"] or "level 1 ended without a win"
    return True, f"hint-only bot won level 1 in {report['presses']} presses"


def gate_store(ctx):
    """Store listing complete and within limits in every locale; 9:16 screenshots present."""
    found = store.check(ctx.dir, ctx.data["locales"], privacy.candidate(ctx.data))
    if not privacy.candidate(ctx.data):
        return found
    # A store candidate also needs its privacy policy page (phase-7/07).
    bad = privacy.problems(ctx.dir)
    old = playconsole.stale(ctx.data["id"], ctx.root)
    bad += [old] if old else []
    if bad:
        return False, "; ".join(bad)
    return found


def gate_feel(ctx):
    """design/feel.json answers every checklist item, all required yes, project unchanged."""
    return feel.check(ctx.dir)


def gate_assets(ctx):
    """assets.json lists every asset file with kind, source, allowed license, sha256 (D-009)."""
    return assets.gate(ctx.dir)


def gate_brief(ctx):
    """design/brief.md complete and scored above the rubric line by a reviewer."""
    return review.check(ctx.dir)


GATES = {
    "brief": gate_brief,
    "launch": gate_launch,
    "rules": gate_rules,
    "solvable": gate_solvable,
    "difficulty": gate_difficulty,
    "i18n": gate_i18n,
    "size": gate_size,
    "monetization": gate_monetization,
    "input": gate_input,
    "onboarding": gate_onboarding,
    "readability": gate_readability,
    "feel": gate_feel,
    "store": gate_store,
    "assets": gate_assets,
}


def verify(game_id, gates, root=ROOT, record=False, out=sys.stdout):
    """Run gates in order; print one line each; return {gate: "pass"|"fail"}."""
    unknown = [g for g in gates if g not in GATES]
    if unknown:
        raise ValueError(f"unknown or not yet available gates: {', '.join(unknown)}")
    log_path = Path(root) / "build" / "logs" / f"verify-{game_id}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    results = {}
    with log_path.open("w") as log:
        ctx = Context(game_id, root, log)
        for name in gates:
            try:
                ok, reason = GATES[name](ctx)
            except (playtest.PlaytestError, OSError, KeyError, ValueError) as exc:
                ok, reason = False, f"{type(exc).__name__}: {str(exc).splitlines()[0][:100]}"
            results[name] = "pass" if ok else "fail"
            ctx.note(f"{name}: {results[name]}", reason)
            print(f"{'PASS' if ok else 'FAIL'} {name} {game_id} {reason}", file=out, flush=True)
    if record:
        path = ctx.dir / "game.json"
        data = json.loads(path.read_text())
        data["gates"] = {**data.get("gates", {}), **results}
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--only", help="comma-separated gates")
    group.add_argument("--stage", action="store_true", help="gates required to leave the stage")
    group.add_argument("--passed", action="store_true",
                       help="gates already passed to reach the stage (CI regression check)")
    parser.add_argument("--record", action="store_true", help="store results in game.json")
    opts = parser.parse_args(argv)
    try:
        data = manifest.load(ROOT / "games" / opts.id / "game.json")
        if opts.only:
            gates = [g.strip() for g in opts.only.split(",") if g.strip()]
        elif opts.stage:
            gates = STAGE_GATES[data["stage"]]
        elif opts.passed:
            gates = passed_gates(data["stage"])
        else:
            gates = list(GATES)
        results = verify(opts.id, gates, record=opts.record)
    except (manifest.ManifestError, ValueError) as exc:
        print(f"verify: {exc}", file=sys.stderr)
        return 2
    return 0 if all(v == "pass" for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
