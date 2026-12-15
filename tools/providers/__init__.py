# SPDX-License-Identifier: AGPL-3.0-or-later
"""Asset providers: each turns a request into a file plus the text for its assets.json entry.

A provider is one small module with a Provider subclass. Keys come only from the
environment (GitHub Secrets in Actions, D-006); a provider whose key is missing is
"not available" and is never an error for a build. Paid or external providers need the
user's decision first (phase-4/06).
"""

import os
from pathlib import Path


class ProviderError(Exception):
    pass


class Result:
    """What a provider made: the file and the text of its assets.json entry."""

    def __init__(self, path, kind, source, license):
        self.path = Path(path)
        self.kind = kind
        self.source = source
        self.license = license


class Provider:
    name = ""
    kinds = ()          # asset kinds it can make (assets.KINDS)
    extension = ""      # file extension of its output, with the dot
    key_env = None      # environment variable holding its API key, if it needs one

    def available(self):
        """(ok, reason): whether it can run here."""
        if self.key_env and not os.environ.get(self.key_env):
            return False, f"{self.key_env} is not set"
        return True, ""

    def make(self, request, out):
        """Write the asset for `request` (text) to `out` (a Path); return a Result."""
        raise NotImplementedError


def registry():
    """Name -> Provider instance of every provider module."""
    from providers import authored_svg, fake, synth
    found = [authored_svg.AuthoredSvg(), synth.Synth(), fake.Fake()]
    return {p.name: p for p in found}


def get(name):
    providers = registry()
    if name not in providers:
        raise ProviderError(f"unknown provider {name!r}; one of {', '.join(sorted(providers))}")
    return providers[name]
