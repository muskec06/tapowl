# SPDX-License-Identifier: AGPL-3.0-or-later
"""fake: deterministic stand-in for an external provider, for tests and dry runs.

It needs a key like a real service would (TAPOWL_FAKE_PROVIDER_KEY) and writes a small SVG
whose content depends only on the request.
"""

import hashlib
from pathlib import Path

from providers import Provider, Result


class Fake(Provider):
    name = "fake"
    kinds = ("image",)
    extension = ".svg"
    key_env = "TAPOWL_FAKE_PROVIDER_KEY"

    def make(self, request, out):
        color = hashlib.sha256(request.encode()).hexdigest()[:6]
        Path(out).write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8">'
            f'<rect width="8" height="8" fill="#{color}"/></svg>\n')
        return Result(out, "image", f"fake provider for tests (request {request!r})",
                      "CC0-1.0")
