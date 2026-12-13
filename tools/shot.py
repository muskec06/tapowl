# SPDX-License-Identifier: AGPL-3.0-or-later
"""Serve a web export locally and save a phone-size screenshot with headless Chromium.

Usage: python3 tools/shot.py <id> [--dir EXPORT_DIR] [--out PNG] [--wait S] [--scale N]
Default export dir: the one tools/export_web.py writes. Needs Node with Playwright.
Prints the PNG path and any browser console errors.
"""

import argparse
import functools
import http.server
import json
import subprocess
import sys
import threading
from pathlib import Path

import export_web

VIEWPORT = (390, 844)
NODE_SCRIPT = r"""
const { chromium } = require('playwright');
const [url, out, waitMs, scale, w, h] = process.argv.slice(1);
(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +scale });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url);
  let started = true;
  try {
    await page.waitForFunction(() => {
      const s = document.getElementById('status');
      return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden';
    }, null, { timeout: 60000 });
  } catch (e) { started = false; }
  await page.waitForTimeout(+waitMs);
  await page.screenshot({ path: out });
  await browser.close();
  console.log(JSON.stringify({ started, errors }));
})().catch(e => { console.log(JSON.stringify({ started: false, errors: [String(e)] })); process.exit(1); });
"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    """Start a background HTTP server for directory; return (server, port)."""
    handler = functools.partial(_Quiet, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def shot(export_dir, out, wait=2.0, scale=1, viewport=VIEWPORT):
    """Screenshot export_dir/index.html; return {"started": bool, "errors": [...]}."""
    export_dir = Path(export_dir)
    if not (export_dir / "index.html").exists():
        raise FileNotFoundError(f"{export_dir}/index.html (run tools/export_web.py first)")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    server, port = serve(export_dir)
    try:
        proc = subprocess.run(
            ["node", "-e", NODE_SCRIPT, f"http://127.0.0.1:{port}/index.html", str(out),
             str(int(wait * 1000)), str(scale), str(viewport[0]), str(viewport[1])],
            capture_output=True, text=True, timeout=180)
    finally:
        server.shutdown()
        server.server_close()
    lines = [l for l in proc.stdout.splitlines() if l.startswith("{")]
    if not lines:
        raise RuntimeError(f"browser failed: {proc.stderr.strip()[-300:]}")
    return json.loads(lines[-1])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("--dir")
    parser.add_argument("--out")
    parser.add_argument("--wait", type=float, default=2.0)
    parser.add_argument("--scale", type=int, default=1)
    opts = parser.parse_args(argv)
    export_dir = Path(opts.dir or export_web.default_out(opts.id))
    out = Path(opts.out or export_dir.parent / f"{opts.id}-{VIEWPORT[0]}x{VIEWPORT[1]}.png")
    try:
        result = shot(export_dir, out, opts.wait, opts.scale)
    except (FileNotFoundError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"shot: {exc}", file=sys.stderr)
        return 1
    print(out)
    for err in result["errors"]:
        print(f"console error: {err}")
    if not result["started"]:
        print("shot: game did not finish loading", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
