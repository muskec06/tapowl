# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/audio.py (OGG conversion and checks) and audio in the assets gate."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import assets
import audio

REQUIRED = os.environ.get("TAPOWL_REQUIRE_FFMPEG") == "1"


def tone(path, seconds=0.4, rate=22050, channels=1, volume=0.3, lead=0.2):
    """A sine tone after `lead` seconds of silence, written by ffmpeg."""
    layout = "mono" if channels == 1 else "stereo"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", f"anullsrc=r={rate}:cl={layout}:d={lead}",
                    "-f", "lavfi", "-i", f"sine=f=660:d={seconds}:sample_rate={rate}",
                    "-filter_complex", f"[1]aformat=channel_layouts={layout}[t];"
                    f"[0][t]concat=n=2:v=0:a=1,volume={volume}", str(path)], check=True)
    return path


@unittest.skipUnless(audio.tools_ready() or REQUIRED, "ffmpeg missing (apt install ffmpeg)")
class AudioTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_convert_trims_normalizes_and_is_repeatable(self):
        src = tone(self.dir / "in.wav", channels=2)
        info = audio.convert(src, self.dir / "a.ogg")
        self.assertEqual((info["codec"], info["channels"], info["rate"]), ("vorbis", 1, audio.RATE))
        self.assertLess(info["seconds"], 0.5)  # leading silence trimmed
        self.assertAlmostEqual(audio.peak_db(self.dir / "a.ogg"), audio.PEAK_DB, delta=0.6)
        self.assertEqual(audio.check(self.dir / "a.ogg"), [])
        audio.convert(src, self.dir / "b.ogg")
        self.assertEqual((self.dir / "a.ogg").read_bytes(), (self.dir / "b.ogg").read_bytes())

    def test_check_rules(self):
        wav = tone(self.dir / "in.wav")
        problems = " ".join(audio.check(wav))
        self.assertIn("not OGG Vorbis", problems)
        self.assertIn("22050 Hz", problems)
        long = tone(self.dir / "long.wav", seconds=3, lead=0.01)
        audio.convert(long, self.dir / "long.ogg", "music")
        self.assertEqual(audio.check(self.dir / "long.ogg", "music"), [])
        self.assertIn("> 2 s for sfx", audio.check(self.dir / "long.ogg", "sfx")[0])
        with self.assertRaises(audio.AudioError):
            audio.convert(long, self.dir / "x.ogg", "sfx")  # still too long after trimming
        quiet = tone(self.dir / "quiet.wav", volume=0.001)
        with self.assertRaisesRegex(audio.AudioError, "silent"):
            audio.convert(quiet, self.dir / "q.ogg")
        self.assertTrue(audio.check(self.dir / "missing.ogg"))

    def test_assets_gate_checks_sounds(self):
        game = self.dir / "game"
        (game / "project" / "audio").mkdir(parents=True)
        audio.convert(tone(self.dir / "in.wav"), game / "project" / "audio" / "beep.ogg")
        (game / "project" / "audio" / "raw.wav").write_bytes(b"RIFF")
        entries = [{"path": "project/audio/beep.ogg", "kind": "sfx", "source": "test tone",
                    "license": "CC0-1.0"},
                   {"path": "project/audio/raw.wav", "kind": "sfx", "source": "test",
                    "license": "CC0-1.0"}]
        (game / "assets.json").write_text(json.dumps({"schema": 1, "assets": entries}))
        assets.fix_checksums(game)
        problems = assets.check(game)
        self.assertEqual(len(problems), 1)
        self.assertIn("raw.wav: .wav is not a sfx file", problems[0])


if __name__ == "__main__":
    unittest.main()
