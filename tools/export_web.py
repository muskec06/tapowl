# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export games for the web (single-threaded, Compatibility renderer).

Usage: python3 tools/export_web.py <id> [--out DIR] [--stock]
       python3 tools/export_web.py --site DIR [--fixture] [--stock]
<id>: export one game to DIR (default $TAPOWL_CACHE/web/<id>, outside the repo).
--site: export every game at stage "demo" or later into DIR/<id>/ and write
DIR/index.html from the registry; --fixture adds a scaffolded blank game.
Uses the slim release template when downloaded (tools/setup_godot.sh --slim, D-038),
else, or with --stock, the stock one (tools/setup_godot.sh --web).
"""

import argparse
import html
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import godot
import manifest
import newgame
import privacy
import registry

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = "web_nothreads_release.zip"
FIXTURE_ID = "fixture-blank"


class ExportError(Exception):
    pass


def template_path():
    version = godot.pinned()["version"].replace("-", ".")
    data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return data / "godot" / "export_templates" / version / TEMPLATE


def default_out(game_id):
    cache = Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl"))
    return cache / "web" / game_id


def export(game_id, out=None, root=ROOT, log=None, stock=False):
    """Export games/<id>/project to out/index.html; return a size report dict.
    stock: use the stock template even when the slim one is downloaded."""
    if not godot.binary_path().exists():
        raise ExportError("Godot not installed (tools/setup_godot.sh)")
    try:
        env, kind = godot.template_env(stock)
    except FileNotFoundError as exc:
        raise ExportError(str(exc)) from None
    if kind == "stock" and not template_path().exists():
        raise ExportError(f"web template missing at {template_path()} (setup_godot.sh --web)")
    game_dir = Path(root) / "games" / game_id
    manifest.load(game_dir / "game.json")
    out = Path(out or default_out(game_id)).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    project = game_dir / "project"
    texts = []
    for args in (["--import"], ["--export-release", "Web", str(out / "index.html")]):
        code, text = godot.run(args, project=project, timeout=600, env=env)
        texts.append(text)
        errors = godot.error_lines(text)
        if code != 0 or errors:
            if log:
                Path(log).write_text("\n".join(texts))
            raise ExportError(errors[0].strip() if errors else f"godot exit {code}")
    if log:
        Path(log).write_text("\n".join(texts))
    if not (out / "index.html").exists() or not (out / "index.pck").exists():
        raise ExportError("export produced no index.html/index.pck")
    files = {p.name: p.stat().st_size for p in out.iterdir() if p.is_file()}
    return {"id": game_id, "out": str(out), "bytes": sum(files.values()),
            "wasm": files.get("index.wasm", 0), "pck": files.get("index.pck", 0),
            "templates": kind}


def index_page(entries):
    """entries: list of dicts with id, title, stage, template."""
    rows = "\n".join(
        f'<li><a href="{html.escape(e["id"])}/">{html.escape(e["title"])}</a>'
        f' <small>{html.escape(e["template"])} · {html.escape(e["stage"])}'
        + (f' · <a href="{html.escape(e["id"])}/privacy/">privacy</a>' if e.get("privacy") else "")
        + '</small></li>'
        for e in entries) or "<li>No demos yet.</li>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>tapowl demos</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 32rem; margin: 2rem auto; padding: 0 1rem; }}
li {{ margin: .75rem 0; font-size: 1.2rem; }}
small {{ color: #666; }}
</style>
</head>
<body>
<h1>tapowl demos</h1>
<ul>
{rows}
</ul>
</body>
</html>
"""


def build_site(site, root=ROOT, fixture=False, stock=False):
    site = Path(site)
    site.mkdir(parents=True, exist_ok=True)
    demo = manifest.STAGES.index("demo")
    games = [g for g in registry.load_games(root) if manifest.STAGES.index(g["stage"]) >= demo]
    entries, reports = [], []
    for g in games:
        reports.append(export(g["id"], site / g["id"], root, stock=stock))
        if privacy.candidate(g):
            # Store candidates: the privacy policy URL for Play Console (phase-7/07).
            privacy.write(Path(root) / "games" / g["id"], site / g["id"] / "privacy", root)
            g = {**g, "privacy": True}
        entries.append(g)
    if fixture:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "games").mkdir()
            newgame.create(FIXTURE_ID, "Pipeline fixture", "blank", root=tmp)
            reports.append(export(FIXTURE_ID, site / FIXTURE_ID, tmp, stock=stock))
        entries.append({"id": FIXTURE_ID, "title": "Pipeline fixture (blank)",
                        "template": "blank", "stage": "fixture"})
    (site / "index.html").write_text(index_page(entries))
    (site / ".nojekyll").write_text("")
    return reports


def _mb(n):
    return f"{n / 1024 / 1024:.1f} MB"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("--out")
    parser.add_argument("--site")
    parser.add_argument("--fixture", action="store_true")
    parser.add_argument("--stock", action="store_true", help="stock template, not the slim one")
    parser.add_argument("--log", default=str(ROOT / "build" / "logs" / "export-web.log"))
    opts = parser.parse_args(argv)
    if bool(opts.id) == bool(opts.site):
        parser.error("give a game id or --site DIR")
    Path(opts.log).parent.mkdir(parents=True, exist_ok=True)
    try:
        if opts.site:
            reports = build_site(opts.site, fixture=opts.fixture, stock=opts.stock)
        else:
            reports = [export(opts.id, opts.out, log=opts.log, stock=opts.stock)]
    except (ExportError, manifest.ManifestError) as exc:
        print(f"export_web: {exc}", file=sys.stderr)
        return 1
    for r in reports:
        print(f"{r['id']}: {_mb(r['bytes'])} (wasm {_mb(r['wasm'])}, pck {r['pck'] // 1024} KB,"
              f" {r['templates']} template)"
              f" -> {r['out']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
