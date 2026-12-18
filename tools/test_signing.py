# SPDX-License-Identifier: AGPL-3.0-or-later
"""Upload-key signing (phase-7/06) and the release check; no Godot needed."""

import base64
import json
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

import export_android
import release_check

ROOT = Path(__file__).resolve().parent.parent


def make_key(folder, alias="up", password="secret-pass-123"):
    path = Path(folder) / "k.p12"
    subprocess.run(["keytool", "-genkeypair", "-keystore", str(path), "-storetype", "PKCS12",
                    "-storepass", password, "-keypass", password, "-alias", alias,
                    "-keyalg", "RSA", "-keysize", "2048", "-validity", "30",
                    "-dname", "CN=tapowl test"], check=True, capture_output=True)
    return path


def env_for(path, alias="up", password="secret-pass-123"):
    return {"ANDROID_UPLOAD_KEYSTORE": base64.b64encode(Path(path).read_bytes()).decode(),
            "ANDROID_UPLOAD_KEYSTORE_PASSWORD": password, "ANDROID_UPLOAD_KEY_ALIAS": alias}


class UploadKeyTest(unittest.TestCase):
    def test_missing_secrets_named_not_valued(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(export_android.ExportError) as ctx:
            export_android.upload_key(tmp, {"ANDROID_UPLOAD_KEYSTORE_PASSWORD": "pw-value"})
        self.assertIn("ANDROID_UPLOAD_KEYSTORE", str(ctx.exception))
        self.assertIn("ANDROID_UPLOAD_KEY_ALIAS", str(ctx.exception))
        self.assertNotIn("pw-value", str(ctx.exception))

    def test_bad_base64_and_other_key_password(self):
        env = {"ANDROID_UPLOAD_KEYSTORE": "not base64!", "ANDROID_UPLOAD_KEYSTORE_PASSWORD": "a",
               "ANDROID_UPLOAD_KEY_ALIAS": "up"}
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(export_android.ExportError, "not base64"):
                export_android.upload_key(tmp, env)
            env.update(ANDROID_UPLOAD_KEYSTORE="QUJD", ANDROID_UPLOAD_KEY_PASSWORD="b")
            with self.assertRaisesRegex(export_android.ExportError, "differs"):
                export_android.upload_key(tmp, env)

    def test_decoded_private_and_env(self):
        env = {"ANDROID_UPLOAD_KEYSTORE": "QUJD\nREVG", "ANDROID_UPLOAD_KEYSTORE_PASSWORD": "pw",
               "ANDROID_UPLOAD_KEY_ALIAS": "up", "ANDROID_UPLOAD_KEY_PASSWORD": "pw"}
        with tempfile.TemporaryDirectory() as tmp:
            key = export_android.upload_key(tmp, env)
            self.assertEqual(Path(key["path"]).read_bytes(), b"ABCDEF")
            self.assertEqual(Path(key["path"]).stat().st_mode & 0o777, 0o600)
            self.assertEqual(export_android.signing_env(key), {
                "GODOT_ANDROID_KEYSTORE_RELEASE_PATH": key["path"],
                "GODOT_ANDROID_KEYSTORE_RELEASE_USER": "up",
                "GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD": "pw"})

    def test_fingerprint_parse(self):
        fp = ":".join(["AB"] * 32)
        text = f"Certificate fingerprints:\n\t SHA1: {':'.join(['CD'] * 20)}\n\t SHA256: {fp.lower()}\n"
        self.assertEqual(export_android._sha256_lines(text), {fp})


@unittest.skipUnless(shutil.which("keytool") and shutil.which("jarsigner"), "JDK tools missing")
class CheckSignedTest(unittest.TestCase):
    def test_upload_key_must_sign(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = export_android.upload_key(tmp, env_for(make_key(tmp)))
            other = Path(tmp) / "other"
            other.mkdir()
            other_key = make_key(other, alias="o", password="other-pass-456")
            jar = Path(tmp) / "a.aab"
            with zipfile.ZipFile(jar, "w") as z:
                z.writestr("base/manifest/AndroidManifest.xml", b"x")
            unsigned = jar.read_bytes()

            def sign(store, alias, password):
                jar.write_bytes(unsigned)
                subprocess.run(["jarsigner", "-keystore", str(store), "-storepass", password,
                                str(jar), alias], check=True, capture_output=True)

            sign(key["path"], "up", "secret-pass-123")
            fp = export_android.check_signed(jar, key)
            self.assertRegex(fp, r"^([0-9A-F]{2}:){31}[0-9A-F]{2}$")
            sign(other_key, "o", "other-pass-456")
            with self.assertRaisesRegex(export_android.ExportError, "not signed by the upload key"):
                export_android.check_signed(jar, key)
            jar.write_bytes(unsigned)
            with self.assertRaisesRegex(export_android.ExportError, "0 signer"):
                export_android.check_signed(jar, key)
            with self.assertRaisesRegex(export_android.ExportError, "cannot read"):
                export_android.check_signed(jar, {**key, "password": "wrong-pass"})


class ReleaseCheckTest(unittest.TestCase):
    def game(self, tmp, stage="release", plugins=True, used=None):
        src = ROOT / "games" / "patchwork" / "game.json"
        data = json.loads(src.read_text())
        data["stage"] = stage
        if not plugins:
            data.pop("release", None)
        folder = Path(tmp) / "games" / "patchwork"
        folder.mkdir(parents=True)
        (folder / "game.json").write_text(json.dumps(data))
        if used is not None:
            (folder / "store").mkdir()
            (folder / "store" / "releases.json").write_text(json.dumps({"version_codes": used}))
        return export_android.version_code(data["version"])

    def test_release_candidate_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = self.game(tmp, used=[1])
            self.assertEqual(release_check.problems("patchwork", tmp), (code, []))

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = self.game(tmp, stage="demo", plugins=False, used=[])
            (Path(tmp) / "games/patchwork/store/releases.json").write_text(
                json.dumps({"version_codes": [code]}))
            _, bad = release_check.problems("patchwork", tmp)
            self.assertEqual(len(bad), 3, bad)
            _, bad = release_check.problems("patchwork", tmp, dry_run=True)
            self.assertEqual(len(bad), 1, bad)
            self.assertIn("not a store candidate", bad[0])

    def test_repo_patchwork_dry_run(self):
        self.assertEqual(release_check.problems("patchwork", dry_run=True)[1], [])


if __name__ == "__main__":
    unittest.main()
