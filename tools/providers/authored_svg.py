# SPDX-License-Identifier: AGPL-3.0-or-later
"""authored-svg: an SVG drawn by hand (by Claude or a person) and handed in as a file."""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from providers import Provider, ProviderError, Result

MAX_BYTES = 64 * 1024
# No scripts, no external or embedded resources: the file must stand on its own.
FORBIDDEN = re.compile(r"<script|<foreignObject|(?:xlink:)?href\s*=\s*[\"'](?!#)|@import|url\((?!#)",
                       re.IGNORECASE)


def check_svg(text):
    """Problems of an SVG text (empty when fine)."""
    problems = []
    if len(text.encode()) > MAX_BYTES:
        problems.append(f"larger than {MAX_BYTES // 1024} KB")
    match = FORBIDDEN.search(text)
    if match:
        problems.append(f"external reference or script: {match.group(0)!r}")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return problems + [f"not valid XML: {exc}"]
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        problems.append("root element is not <svg>")
    elif "viewBox" not in root.attrib:
        problems.append("no viewBox")
    return problems


class AuthoredSvg(Provider):
    name = "authored-svg"
    kinds = ("image",)
    extension = ".svg"

    def make(self, request, out, note="hand-written SVG"):
        """request: path of the SVG file to take in."""
        src = Path(request)
        if not src.is_file():
            raise ProviderError(f"{src}: no such SVG file")
        text = src.read_text(encoding="utf-8")
        problems = check_svg(text)
        if problems:
            raise ProviderError(f"{src.name}: " + "; ".join(problems))
        Path(out).write_text(text, encoding="utf-8")
        return Result(out, "image", f"authored for tapowl (vector, {note})",
                      "AGPL-3.0-or-later")
