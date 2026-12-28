"""Run with python -m unittest discover -s tests -v. No network or user skill paths."""
import contextlib
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/install-clean-doc-writing/scripts/install.py"
spec = importlib.util.spec_from_file_location("cdw", SCRIPT)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def archive(files, link=False):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for rel, data in files.items():
            entry = zipfile.ZipInfo(app.NAME + "/" + rel)
            if link and rel == "SKILL.md":
                entry.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(entry, data)
    return out.getvalue()


class Installation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.paths = app.targets(self.root, "both")
        self.files = dict(zip(app.FILES, [b"---\r\nname: clean-doc-writing\r\n---\r\nfixture",
                                          b"test\r\n", "测试\n".encode()]))
        self.raw = archive(self.files)
        out = contextlib.redirect_stdout(io.StringIO())
        out.__enter__()
        self.addCleanup(out.__exit__, None, None, None)

    def run_cli(self, replies):
        with patch.object(sys, "argv", ["install.py"]), patch("builtins.input", side_effect=replies), \
                patch.object(Path, "home", return_value=self.root / "home"), \
                patch.object(Path, "cwd", return_value=self.root / "project"), \
                patch.object(app, "fetch", return_value=self.files) as mock:
            app.main()
            return mock.call_count

    def test_tool_scope_matrix(self):
        for tool in ["both", "claude", "codex"]:
            with tempfile.TemporaryDirectory(dir=self.root) as tmp:
                self.root = Path(tmp)
                for scope, folder in [("project", "project"), ("global", "home")]:
                    base = self.root / folder
                    base.mkdir()
                    self.assertEqual(self.run_cli([tool, scope, "YES"]), 1)
                    self.assertEqual({p.name for p in base.iterdir()},
                                     {".claude", ".agents"} if tool == "both" else {app.TOOLS[tool]})
                    for dest in app.targets(base, tool):
                        app.verify(dest, self.files)
                self.root = self.root.parent

    def test_cancel_before_download(self):
        (self.root / "home").mkdir()
        self.assertEqual(self.run_cli(["both", "global", "no"]), 0)
        self.assertFalse(list((self.root / "home").iterdir()))

    def test_decline_replacement(self):
        dest = self.paths[1]
        dest.mkdir(parents=True)
        with patch("builtins.input", return_value="no"):
            self.assertEqual(app.plan(self.paths), [])
        self.assertFalse(self.paths[0].exists())
        self.assertTrue(dest.is_dir())

    def test_backup(self):
        dest = self.paths[0]
        dest.mkdir(parents=True)
        (dest / "custom").write_bytes(b"old")
        with patch("builtins.input", side_effect=["REPLACE", "YES"]):
            items = app.plan([dest])
        app.deploy(items, self.files)
        app.verify(dest, self.files)
        self.assertEqual((items[0][2] / "custom").read_bytes(), b"old")
        self.assertFalse((dest / "custom").exists())

    def test_rollback_after_second_write(self):
        for dest in self.paths:
            dest.mkdir(parents=True)
            (dest / "custom").write_bytes(b"old")
        with patch("builtins.input", side_effect=["REPLACE", "REPLACE", "YES"]):
            plan = app.plan(self.paths)
        with patch.object(app, "verify", side_effect=[None, None, None, OSError("simulated")]), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(OSError):
            app.deploy(plan, self.files)
        for dest in self.paths:
            self.assertEqual((dest / "custom").read_bytes(), b"old")
            self.assertFalse((dest / "SKILL.md").exists())

    def test_collision_after_confirmation(self):
        with patch("builtins.input", return_value="YES"):
            items = app.plan(self.paths)
        self.paths[0].mkdir(parents=True)
        with self.assertRaises(ValueError):
            app.deploy(items, self.files)

    def test_reject_missing_empty_wrong_name_or_unexpected_path(self):
        for data in (dict(list(self.files.items())[1:]),
                     {**self.files, app.FILES[1]: b" "},
                     {**self.files, "SKILL.md": b"---\nname: other\n---"},
                     {**self.files, "../extra": b"x"}):
            with self.assertRaises(ValueError):
                app.unpack(archive(data))
        with self.assertRaises(ValueError):
            app.unpack(archive(self.files, link=True))

    def test_pin_and_preservation(self):
        source = self.root / "local.zip"
        source.write_bytes(self.raw)
        with self.assertRaises(ValueError):
            app.fetch(source)
        with patch.object(app, "SHA256", hashlib.sha256(self.raw).hexdigest()):
            self.assertEqual(app.fetch(source), self.files)
        self.assertEqual(source.read_bytes(), self.raw)

    def test_network_transport_fixture(self):
        stream = io.BytesIO(self.raw)
        stream.geturl = lambda: app.URL
        with patch.object(app.urllib.request, "urlopen", return_value=stream), \
                patch.object(app, "SHA256", hashlib.sha256(self.raw).hexdigest()):
            self.assertEqual(app.fetch(), self.files)
        self.assertTrue(stream.closed)

    @unittest.skipUnless(os.getenv("CDW_TEST_ZIP"), "Optional original ZIP not supplied")
    def test_original_in_isolation(self):
        source = Path(os.environ["CDW_TEST_ZIP"])
        payload = app.fetch(source)
        with patch("builtins.input", return_value="YES"):
            items = app.plan(self.paths)
        app.deploy(items, payload)
        with zipfile.ZipFile(source) as z:
            for dest in self.paths:
                for rel in app.FILES:
                    self.assertEqual((dest / rel).read_bytes(), z.read(app.NAME + "/" + rel))


if __name__ == "__main__":
    unittest.main()
