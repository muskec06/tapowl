# SPDX-License-Identifier: AGPL-3.0-or-later
"""synth: a kit synth preset (kit/audio/synth.gd) rendered to WAV by headless Godot
(asset_add.py converts it to OGG)."""

import re
import shutil
import tempfile
from pathlib import Path

import godot
from providers import Provider, ProviderError, Result

ROOT = Path(__file__).resolve().parents[2]
SYNTH = ROOT / "kit" / "audio" / "synth.gd"
RENDER = """extends SceneTree

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var Synth := load("res://synth.gd")
	if not Synth.has(args[0]):
		printerr("RENDER unknown preset " + args[0])
		quit(2)
		return
	var err: int = Synth.make(args[0]).save_to_wav(args[1])
	print("RENDER %s" % ("ok" if err == OK else "error %d" % err))
	quit(0 if err == OK else 1)
"""


def presets():
    """Preset names declared in synth.gd."""
    block = SYNTH.read_text().split("const PRESETS", 1)[1].split("}", 1)[0]
    return re.findall(r'"([a-z_]+)"\s*:', block)


class Synth(Provider):
    name = "synth"
    kinds = ("sfx",)
    extension = ".wav"

    def available(self):
        if not godot.binary_path().exists():
            return False, "Godot not installed (tools/setup_godot.sh)"
        return True, ""

    def make(self, request, out):
        """request: a synth preset name (tap, pop, success, fail ...)."""
        if request not in presets():
            raise ProviderError(f"unknown synth preset {request!r}; one of {', '.join(presets())}")
        out = Path(out).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text("config_version=5\n")
            shutil.copy(SYNTH, project / "synth.gd")
            (project / "render.gd").write_text(RENDER)
            code, text = godot.run(["--script", "res://render.gd", "--", request, str(out)],
                                   project=project, timeout=120)
        if code != 0 or "RENDER ok" not in text or not out.is_file():
            raise ProviderError(f"synth render failed (code {code}): {text.strip()[-300:]}")
        return Result(out, "sfx", f"rendered from the kit synth preset {request!r} "
                      "(kit/audio/synth.gd), converted to OGG", "AGPL-3.0-or-later")
