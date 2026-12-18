# SPDX-License-Identifier: AGPL-3.0-or-later
"""Idea queue tools (ideas/README.md).

  check [file...]              check idea files (default: every NNNN-*.md in ideas/);
                               one line per problem, exit 1 when any file fails
  review <file> record '<json>' store an independent reviewer's answer
                               (docs/idea-rubric.md) as the idea's "- Review:" line
  start <file|idea:file> [--force]
                               create games/<slug>/ from a passing idea (newgame.py),
                               keep the idea as design/idea.md, delete the idea file

The review line is bound to the idea text by a hash, so an edited idea needs a new review.
"""

import datetime
import json
import re
import sys
from pathlib import Path

import manifest
from review import brief_hash

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 15
FIELDS = ("Mechanic", "Template", "Theme", "Hook", "Monetization fit", "Risk")
NAME = re.compile(r"^(\d{4})-(.+)\.md$")
TITLE = re.compile(r"^#\s+\S")
FIELD = re.compile(r"^-\s*([A-Za-z ]+?):\s*(.*?)\s*$")
TEMPLATE_WORD = re.compile(r"^([a-z][a-z0-9-]*)")
# Templates a game can be started from; blank is for pipeline tests only.
GAME_TEMPLATES = tuple(t for t in manifest.TEMPLATES if t != "blank")
CRITERIA = ("originality", "template_fit", "hook", "monetization", "scope", "store_safety")
PASS_TOTAL = 22
PASS_MIN = 3
SAFETY_MIN = 4
REVIEW = re.compile(r"^-\s*Review:\s*(pass|fail) (\d+)/30 \S+ ([0-9a-f]{12})\b.*$", re.M)
REVIEW_LINE = re.compile(r"^-\s*Review:.*\n?", re.M)


class IdeaError(Exception):
    pass


def idea_hash(text):
    """Hash of the idea without its review line (first 12 hex chars)."""
    return brief_hash(REVIEW_LINE.sub("", text))[:12]


def score_problems(scores):
    """Missing or out-of-range scores, or a review below the pass line."""
    missing = [c for c in CRITERIA if c not in scores]
    if missing:
        return [f"review misses criteria: {', '.join(missing)}"]
    bad = [c for c in CRITERIA if not isinstance(scores[c], int) or isinstance(scores[c], bool)
           or not 1 <= scores[c] <= 5]
    if bad:
        return [f"scores must be integers 1..5: {', '.join(bad)}"]
    out = []
    total = sum(scores[c] for c in CRITERIA)
    if total < PASS_TOTAL:
        out.append(f"score {total}/30 < {PASS_TOTAL}")
    low = [c for c in CRITERIA if scores[c] < PASS_MIN]
    if low:
        out.append(f"below {PASS_MIN}: {', '.join(low)}")
    if scores["store_safety"] < SAFETY_MIN and "store_safety" not in low:
        out.append(f"store_safety below {SAFETY_MIN}")
    return out


def review_line(answer, text, today=None):
    """The "- Review:" line for a reviewer answer (dict or JSON text) on this idea text."""
    if isinstance(answer, str):
        try:
            answer = json.loads(answer)
        except json.JSONDecodeError as exc:
            raise IdeaError(f"reviewer answer is not JSON: {exc}") from exc
    if not isinstance(answer, dict) or not isinstance(answer.get("scores"), dict):
        raise IdeaError('reviewer answer needs {"scores": {...}, "note": "..."}')
    scores = answer["scores"]
    found = score_problems(scores)
    if found and found[0].startswith(("review misses", "scores must")):
        raise IdeaError(found[0])
    total = sum(scores[c] for c in CRITERIA)
    verdict = "fail" if found else "pass"
    detail = " ".join(f"{c}={scores[c]}" for c in CRITERIA)
    date = today or datetime.date.today().isoformat()
    return f"- Review: {verdict} {total}/30 {date} {idea_hash(text)} ({detail})"


def record(path, answer, today=None):
    """Write (or replace) the review line of an idea file; return the line."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    line = review_line(answer, text, today)
    body = REVIEW_LINE.sub("", text).rstrip("\n")
    path.write_text(body + "\n" + line + "\n", encoding="utf-8")
    return line


def review_problems(text):
    """[] when the idea has a passing review that matches its text."""
    found = REVIEW.search(text)
    if not found:
        return ["not reviewed (docs/idea-rubric.md, then ideas.py review <file> record)"]
    if found.group(3) != idea_hash(text):
        return ["idea changed after the review; review again"]
    if found.group(1) != "pass":
        return [f"review failed ({found.group(2)}/30)"]
    return []


def idea_files(root=ROOT):
    return sorted((Path(root) / "ideas").glob("[0-9][0-9][0-9][0-9]-*.md"))


def slug_of(name):
    found = NAME.match(name)
    return found.group(2) if found else None


def fields(text):
    """Field name -> value for the `- Name: value` lines of an idea."""
    out = {}
    for line in text.splitlines():
        found = FIELD.match(line)
        if found:
            out.setdefault(found.group(1).strip(), found.group(2))
    return out


def template_of(text):
    found = TEMPLATE_WORD.match(fields(text).get("Template", ""))
    return found.group(1) if found else None


def problems(name, text):
    """Problems of one idea file given its file name and text; [] when it is fine."""
    out = []
    found = NAME.match(name)
    if not found:
        out.append("name is not NNNN-<slug>.md")
    elif not manifest.SLUG.match(found.group(2)):
        out.append(f"slug '{found.group(2)}' is not a game id (a-z, 0-9, -, 2-32 chars)")
    lines = text.rstrip("\n").splitlines()
    if len(lines) > MAX_LINES:
        out.append(f"{len(lines)} lines > {MAX_LINES}")
    if not lines or not TITLE.match(lines[0]):
        out.append("first line is not '# <working title>'")
    values = fields(text)
    for field in FIELDS:
        if field not in values:
            out.append(f"missing field: {field}")
        elif not values[field]:
            out.append(f"empty field: {field}")
    if values.get("Template"):
        template = template_of(text)
        if template not in GAME_TEMPLATES:
            out.append(f"template '{template}' is not one of {', '.join(GAME_TEMPLATES)}")
    if not out:
        out += review_problems(text)
    return out


def check(paths):
    """{file name: [problems]} for the files that fail, duplicate numbers included."""
    failed = {}
    numbers = {}
    for path in paths:
        path = Path(path)
        found = problems(path.name, path.read_text(encoding="utf-8"))
        number = path.name[:4]
        if NAME.match(path.name):
            if number in numbers:
                found.append(f"number {number} also used by {numbers[number]}")
            else:
                numbers[number] = path.name
        if found:
            failed[path.name] = found
    return failed


def resolve(arg, root=ROOT):
    """An idea path from a path, a file name in ideas/ or `idea:<file>` (registry.py next)."""
    if arg.startswith("idea:"):
        arg = arg[len("idea:"):]
    path = Path(arg)
    if not path.is_file():
        path = Path(root) / "ideas" / Path(arg).name
    if not path.is_file():
        raise IdeaError(f"idea not found: {arg}")
    return path


def title_of(text):
    return text.splitlines()[0].lstrip("#").strip()


def start(path, root=ROOT, force=False, today=None):
    """Create the game for a passing idea; return its folder. Raise IdeaError."""
    import newgame  # newgame imports registry, which imports this module
    import registry
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    failed = check(idea_files(root) if path.parent == Path(root) / "ideas" else [path])
    if path.name in failed:
        raise IdeaError(f"{path.name}: {'; '.join(failed[path.name])}")
    template = template_of(text)
    games = registry.load_games(Path(root))
    blocked = registry.blocked_template(games)
    if template == blocked and not force:
        raise IdeaError(f"the last {registry.MAX_SAME_TEMPLATE} games use {template} "
                        "(D-016); take another idea or pass --force")
    game_id = slug_of(path.name)
    if (Path(root) / "games" / game_id).exists():
        raise IdeaError(f"games/{game_id} already exists; rename the idea file")
    values = fields(text)
    try:
        game_dir = newgame.create(game_id, title_of(text), template, values["Theme"],
                                  root=root, today=today)
    except (newgame.ScaffoldError, manifest.ManifestError) as exc:
        raise IdeaError(str(exc)) from exc
    (game_dir / "design" / "idea.md").write_text(text, encoding="utf-8")
    gitkeep = game_dir / "design" / ".gitkeep"
    if gitkeep.exists():
        gitkeep.unlink()
    path.unlink()
    return game_dir


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "start" and len(args) in (2, 3) and args[2:] in ([], ["--force"]):
        try:
            game_dir = start(resolve(args[1]), force=len(args) == 3)
        except (IdeaError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"created games/{game_dir.name} (template {manifest.load(game_dir / 'game.json')['template']}); "
              "idea moved to design/idea.md; registry updated")
        return 0
    if len(args) == 4 and args[0] == "review" and args[2] == "record":
        try:
            line = record(Path(args[1]), args[3])
        except (IdeaError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(line)
        args = ["check", args[1]]
    if not args or args[0] != "check":
        print(__doc__, file=sys.stderr)
        return 2
    paths = [Path(a) for a in args[1:]] or idea_files()
    missing = [p for p in paths if not p.is_file()]
    if missing:
        print(f"not found: {missing[0]}", file=sys.stderr)
        return 1
    failed = check(paths)
    for name, found in failed.items():
        for problem in found:
            print(f"FAIL idea {name}: {problem}")
    if failed:
        return 1
    print(f"PASS ideas {len(paths)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
