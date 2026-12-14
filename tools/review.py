# SPDX-License-Identifier: AGPL-3.0-or-later
"""Brief review: record an independent reviewer's rubric scores and check them.

Usage:
  python3 tools/review.py <id> record '<reviewer JSON answer>'
  python3 tools/review.py <id> check
The reviewer (a fresh agent given only docs/rubric.md and design/brief.md) answers
{"scores": {...}, "note": "..."}; `record` stores it in design/review.json with the
brief's hash, so any later change to the brief needs a new review.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CRITERIA = ("clarity", "theme", "template_fit", "hook", "monetization", "scope")
PASS_TOTAL = 22
PASS_MIN = 3
MAX_BRIEF_LINES = 60
SECTIONS = ("Pitch", "Core loop", "Theme", "Level plan", "Feel", "Monetization", "Risks")


class ReviewError(Exception):
    pass


def brief_hash(text):
    """sha256 of the brief with line endings and trailing spaces normalized."""
    norm = "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").strip().split("\n"))
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def brief_problems(text):
    """Missing sections, TODO markers or a brief that is too long."""
    problems = []
    lines = text.strip().split("\n")
    if len(lines) > MAX_BRIEF_LINES:
        problems.append(f"brief has {len(lines)} lines > {MAX_BRIEF_LINES}")
    headings = set(re.findall(r"^## (.+?)\s*$", text, re.M))
    missing = [s for s in SECTIONS if s not in headings]
    if missing:
        problems.append(f"brief misses sections: {', '.join(missing)}")
    if re.search(r"\bTODO\b", text):
        problems.append("brief still has TODO")
    return problems


def score_problems(scores):
    """Scores outside 1..5, missing criteria, or below the pass line."""
    problems = []
    missing = [c for c in CRITERIA if c not in scores]
    if missing:
        return [f"review misses criteria: {', '.join(missing)}"]
    bad = [c for c in CRITERIA if not isinstance(scores[c], int) or not 1 <= scores[c] <= 5]
    if bad:
        return [f"scores must be integers 1..5: {', '.join(bad)}"]
    total = sum(scores[c] for c in CRITERIA)
    if total < PASS_TOTAL:
        problems.append(f"score {total}/30 < {PASS_TOTAL}")
    low = [c for c in CRITERIA if scores[c] < PASS_MIN]
    if low:
        problems.append(f"below {PASS_MIN}: {', '.join(low)}")
    return problems


def record(game_dir, answer, today=None):
    """Store a reviewer answer (dict or JSON text) for the current brief."""
    game_dir = Path(game_dir)
    if isinstance(answer, str):
        try:
            answer = json.loads(answer)
        except json.JSONDecodeError as exc:
            raise ReviewError(f"reviewer answer is not JSON: {exc}") from exc
    if not isinstance(answer, dict) or not isinstance(answer.get("scores"), dict):
        raise ReviewError('reviewer answer needs {"scores": {...}, "note": "..."}')
    brief = (game_dir / "design" / "brief.md").read_text(encoding="utf-8")
    review = {
        "schema": 1,
        "date": today or datetime.date.today().isoformat(),
        "reviewer": "independent agent: docs/rubric.md and design/brief.md only",
        "brief_sha256": brief_hash(brief),
        "scores": {c: answer["scores"].get(c) for c in CRITERIA},
        "total": sum(v for v in answer["scores"].values() if isinstance(v, int)),
        "note": str(answer.get("note", ""))[:600],
    }
    path = game_dir / "design" / "review.json"
    path.write_text(json.dumps(review, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return review


def check(game_dir):
    """Return (ok, reason) for the brief gate."""
    game_dir = Path(game_dir)
    brief_path = game_dir / "design" / "brief.md"
    if not brief_path.exists():
        return False, "design/brief.md missing"
    brief = brief_path.read_text(encoding="utf-8")
    problems = brief_problems(brief)
    if problems:
        return False, problems[0]
    review_path = game_dir / "design" / "review.json"
    if not review_path.exists():
        return False, "design/review.json missing (run the reviewer, then review.py record)"
    try:
        review = json.loads(review_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False, "design/review.json is not valid JSON"
    if review.get("brief_sha256") != brief_hash(brief):
        return False, "brief changed after the review; review again"
    problems = score_problems(review.get("scores") or {})
    if problems:
        return False, problems[0]
    return True, f"review {review['total']}/30, brief complete"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("action", choices=("record", "check"))
    parser.add_argument("answer", nargs="?", help="reviewer JSON answer (record)")
    args = parser.parse_args(argv)
    game_dir = ROOT / "games" / args.id
    try:
        if args.action == "record":
            if not args.answer:
                raise ReviewError("record needs the reviewer JSON answer")
            review = record(game_dir, args.answer)
            print(f"recorded {review['total']}/30")
        ok, reason = check(game_dir)
    except (ReviewError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{'PASS' if ok else 'FAIL'} brief {args.id} {reason}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
