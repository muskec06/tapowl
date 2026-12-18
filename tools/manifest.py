# SPDX-License-Identifier: AGPL-3.0-or-later
"""Load and validate a game manifest (games/<id>/game.json), schema v1.

Errors are short and positioned: `<file>:<field> <message>`.

game.json v1 fields (all required unless marked optional):
  schema        1
  id            lowercase slug, equal to the folder name
  title         display title (localized titles live in the game's i18n files)
  template      one of TEMPLATES
  theme         short description of the original setting
  stage         one of STAGES (docs/PROJECT.md section 4)
  state         active | partial | paused   (partial = last step unfinished)
  created       YYYY-MM-DD
  updated       YYYY-MM-DD
  version       semver of the game
  kit_version   semver of the vendored kit
  locales       list of locale codes; must contain "en" and "tr"
  viewport      {width, height, orientation: portrait|landscape}
  playtest      {episodes, max_steps, seed, levels (optional, default 1),
                 difficulty (optional): {random_max_win, greedy_min_win} as 0..1}
  monetization  {rewarded: [placement...],
                 interstitial: {first_level, every_levels},
                 products: [{id, type: consumable|non_consumable, price_usd}]}
  gates         optional {<gate>: pass|fail}; written by tools/verify
  release       optional {android_plugins: bool}; true for a store candidate, set by
                `tools/stage.py <id> candidate --confirmed-by-user` (D-054)
Usage: python3 tools/manifest.py <game.json>...
"""

import json
import re
import sys
from pathlib import Path

SCHEMA = 1
STAGES = ("brief", "greybox", "content", "polish", "verified", "demo", "release")
STATES = ("active", "partial", "paused")
TEMPLATES = ("blank", "sort", "block", "merge")  # blank: pipeline tests only
GATES = ("brief", "launch", "rules", "solvable", "difficulty", "input", "onboarding",
         "readability", "i18n", "size", "monetization", "feel", "store", "assets")
GATE_RESULTS = ("pass", "fail")
REWARDED = ("hint", "undo", "extra_move", "continue", "extra_container", "double_reward")
PRODUCT_TYPES = ("consumable", "non_consumable")
REQUIRED_LOCALES = ("en", "tr")
DIFFICULTY_KEYS = ("random_max_win", "greedy_min_win")
SIZE_KEYS = ("web_total", "web_download", "apk", "aab", "android_download", "audio")  # bytes

SLUG = re.compile(r"^[a-z][a-z0-9-]{1,31}$")
SNAKE = re.compile(r"^[a-z][a-z0-9_]{1,39}$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LOCALE = re.compile(r"^[a-z]{2}(_[A-Z]{2})?$")


class ManifestError(Exception):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


class _Checker:
    def __init__(self, path):
        self.path = path
        self.errors = []

    def err(self, field, message):
        self.errors.append(f"{self.path}:{field} {message}")

    def get(self, obj, key, kind, field, optional=False):
        """Return obj[key] if present and of the right type, else None."""
        if not isinstance(obj, dict):
            return None
        if key not in obj:
            if not optional:
                self.err(field, "missing")
            return None
        value = obj[key]
        if kind is int and isinstance(value, bool) or not isinstance(value, kind):
            names = kind.__name__ if isinstance(kind, type) else "/".join(k.__name__ for k in kind)
            self.err(field, f"must be {names}")
            return None
        return value

    def match(self, obj, key, pattern, field, what):
        value = self.get(obj, key, str, field)
        if value is not None and not pattern.match(value):
            self.err(field, f"must be {what}, got {value!r}")
        return value

    def choice(self, obj, key, options, field, optional=False):
        value = self.get(obj, key, str, field, optional)
        if value is not None and value not in options:
            self.err(field, f"must be one of {', '.join(options)}, got {value!r}")
        return value

    def positive(self, obj, key, field, minimum=1):
        value = self.get(obj, key, int, field)
        if value is not None and value < minimum:
            self.err(field, f"must be >= {minimum}")
        return value

    def text(self, obj, key, field):
        value = self.get(obj, key, str, field)
        if value is not None and not value.strip():
            self.err(field, "must not be empty")
        return value


def validate(data, path="game.json", folder_id=None):
    """Return a list of error strings for manifest data (empty when valid)."""
    c = _Checker(path)
    if not isinstance(data, dict):
        c.err("", "top level must be an object")
        return c.errors

    schema = c.get(data, "schema", int, "schema")
    if schema is not None and schema != SCHEMA:
        c.err("schema", f"must be {SCHEMA}")
    game_id = c.match(data, "id", SLUG, "id", "a lowercase slug")
    if folder_id is not None and game_id is not None and game_id != folder_id:
        c.err("id", f"must equal folder name {folder_id!r}")
    c.text(data, "title", "title")
    c.choice(data, "template", TEMPLATES, "template")
    c.text(data, "theme", "theme")
    c.choice(data, "stage", STAGES, "stage")
    c.choice(data, "state", STATES, "state")
    created = c.match(data, "created", DATE, "created", "YYYY-MM-DD")
    updated = c.match(data, "updated", DATE, "updated", "YYYY-MM-DD")
    if created and updated and DATE.match(created) and DATE.match(updated) and updated < created:
        c.err("updated", "must not be before created")
    c.match(data, "version", SEMVER, "version", "semver x.y.z")
    c.match(data, "kit_version", SEMVER, "kit_version", "semver x.y.z")

    locales = c.get(data, "locales", list, "locales")
    if locales is not None:
        for i, loc in enumerate(locales):
            if not isinstance(loc, str) or not LOCALE.match(loc):
                c.err(f"locales[{i}]", f"must be a locale code like en or pt_BR, got {loc!r}")
        if len(set(map(str, locales))) != len(locales):
            c.err("locales", "has duplicates")
        for need in REQUIRED_LOCALES:
            if need not in locales:
                c.err("locales", f"must include {need!r}")

    view = c.get(data, "viewport", dict, "viewport")
    if view is not None:
        c.positive(view, "width", "viewport.width", 100)
        c.positive(view, "height", "viewport.height", 100)
        c.choice(view, "orientation", ("portrait", "landscape"), "viewport.orientation")

    play = c.get(data, "playtest", dict, "playtest")
    if play is not None:
        c.positive(play, "episodes", "playtest.episodes")
        c.positive(play, "max_steps", "playtest.max_steps")
        c.positive(play, "seed", "playtest.seed", 0)
        if "levels" in play:
            c.positive(play, "levels", "playtest.levels")
        diff = c.get(play, "difficulty", dict, "playtest.difficulty", optional=True)
        if diff is not None:
            for key in DIFFICULTY_KEYS:
                field = f"playtest.difficulty.{key}"
                rate = c.get(diff, key, (int, float), field)
                if rate is not None and (isinstance(rate, bool) or not 0 <= rate <= 1):
                    c.err(field, "must be between 0 and 1")
            for key in diff:
                if key not in DIFFICULTY_KEYS:
                    c.err(f"playtest.difficulty.{key}", "unknown field")

    money = c.get(data, "monetization", dict, "monetization")
    if money is not None:
        _check_monetization(c, money)

    gates = c.get(data, "gates", dict, "gates", optional=True)
    if gates is not None:
        for name in gates:
            if name not in GATES:
                c.err(f"gates.{name}", "unknown gate")
            else:
                c.choice(gates, name, GATE_RESULTS, f"gates.{name}")

    size = c.get(data, "size", dict, "size", optional=True)
    if size is not None:
        for key, value in size.items():
            if key == "measured":
                c.match(size, key, DATE, "size.measured", "YYYY-MM-DD")
            elif key not in SIZE_KEYS:
                c.err(f"size.{key}", "unknown field")
            elif isinstance(value, bool) or not isinstance(value, int) or value < 0:
                c.err(f"size.{key}", "must be a byte count")

    rel = c.get(data, "release", dict, "release", optional=True)
    if rel is not None:
        for key, value in rel.items():
            if key != "android_plugins":
                c.err(f"release.{key}", "unknown field")
            elif not isinstance(value, bool):
                c.err("release.android_plugins", "must be true or false")

    known = {"schema", "id", "title", "template", "theme", "stage", "state", "created",
             "updated", "version", "kit_version", "locales", "viewport", "playtest",
             "monetization", "gates", "size", "release"}
    for key in data:
        if key not in known:
            c.err(key, "unknown field")
    return c.errors


def _check_monetization(c, money):
    rewarded = c.get(money, "rewarded", list, "monetization.rewarded")
    if rewarded is not None:
        for i, name in enumerate(rewarded):
            if name not in REWARDED:
                c.err(f"monetization.rewarded[{i}]",
                      f"must be one of {', '.join(REWARDED)}, got {name!r}")
    inter = c.get(money, "interstitial", dict, "monetization.interstitial")
    if inter is not None:
        # PROJECT.md section 8: no interstitial before level 5.
        c.positive(inter, "first_level", "monetization.interstitial.first_level", 5)
        c.positive(inter, "every_levels", "monetization.interstitial.every_levels")
    products = c.get(money, "products", list, "monetization.products")
    if products is None:
        return
    seen = set()
    for i, prod in enumerate(products):
        field = f"monetization.products[{i}]"
        if not isinstance(prod, dict):
            c.err(field, "must be an object")
            continue
        pid = c.match(prod, "id", SNAKE, f"{field}.id", "a snake_case id")
        if pid in seen:
            c.err(f"{field}.id", f"duplicate {pid!r}")
        seen.add(pid)
        c.choice(prod, "type", PRODUCT_TYPES, f"{field}.type")
        price = c.get(prod, "price_usd", (int, float), f"{field}.price_usd")
        if price is not None and (isinstance(price, bool) or not 0 < price <= 100):
            c.err(f"{field}.price_usd", "must be between 0 and 100")


def load(path):
    """Load and validate a game.json; return the data or raise ManifestError."""
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ManifestError([f"{path}: file not found"])
    except json.JSONDecodeError as exc:
        raise ManifestError([f"{path}:line {exc.lineno} invalid JSON: {exc.msg}"])
    errors = validate(data, path, folder_id=path.parent.name)
    if errors:
        raise ManifestError(errors)
    return data


def main(argv=None):
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    failed = 0
    for p in paths:
        try:
            load(p)
        except ManifestError as exc:
            failed += 1
            print(exc)
    print(f"{len(paths) - failed}/{len(paths)} manifests valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
