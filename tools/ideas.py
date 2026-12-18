# SPDX-License-Identifier: AGPL-3.0-or-later
"""Idea queue tools (ideas/README.md).

  check [file...]   check idea files (default: every NNNN-*.md in ideas/); one line per
                    problem, exit 1 when any file fails
"""

import re
import sys
from pathlib import Path

import manifest

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 15
FIELDS = ("Mechanic", "Template", "Theme", "Hook", "Monetization fit", "Risk")
NAME = re.compile(r"^(\d{4})-(.+)\.md$")
TITLE = re.compile(r"^#\s+\S")
FIELD = re.compile(r"^-\s*([A-Za-z ]+?):\s*(.*?)\s*$")
TEMPLATE_WORD = re.compile(r"^([a-z][a-z0-9-]*)")
# Templates a game can be started from; blank is for pipeline tests only.
GAME_TEMPLATES = tuple(t for t in manifest.TEMPLATES if t != "blank")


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


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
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
