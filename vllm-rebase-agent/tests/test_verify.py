import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from pipeline import verify


class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = pathlib.Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / "README.md").write_text("fixture\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def commit(self):
        self.git("add", ".")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture")

    def verify(self):
        return verify.verify({"kind": "merge", "onto_ref": self.base},
                             str(self.repo), syntax_files=[])

    def test_clean_merge_rejects_runtime_annotation_nameerror(self):
        # This compiles, but defining the class raises the reported NameError.
        source = "class Serving:\n    async def check(self, request: AnyRequest):\n        pass\n"
        compile(source, "serving.py", "exec")
        namespace = {}
        with self.assertRaisesRegex(NameError, "AnyRequest"):
            exec(source, namespace)
            # Python 3.14 defers annotations; Python 3.12 fails during exec.
            _ = namespace["Serving"].check.__annotations__
        (self.repo / "serving.py").write_text(source)
        # Project lint ignores must not bypass this push gate.
        (self.repo / "ruff.toml").write_text('lint.ignore = ["F821"]\n')
        self.commit()
        result = self.verify()
        self.assertFalse(result["verified"])
        failed = [check for check in result["checks"] if not check["ok"]]
        self.assertEqual(len(failed), 1)
        self.assertIn("AnyRequest", failed[0]["detail"])
        self.assertIn("F821", failed[0]["detail"])

        fixed = "from pathlib import Path as AnyRequest\n\n" + source
        exec(fixed, namespace)
        self.assertIs(namespace["Serving"].check.__annotations__["request"], pathlib.Path)
        (self.repo / "serving.py").write_text(fixed)
        self.commit()
        self.assertTrue(self.verify()["verified"])

    def test_missing_linter_blocks_verification(self):
        (self.repo / "serving.py").write_text("value = 1\n")
        self.commit()
        real_run = subprocess.run

        def run(args, **kwargs):
            if args[0] == "ruff":
                raise FileNotFoundError("ruff")
            return real_run(args, **kwargs)

        with mock.patch.object(verify.subprocess, "run", side_effect=run):
            result = self.verify()
        self.assertFalse(result["verified"])
        self.assertTrue(any(not check["ok"] and "F821" in check["name"]
                            for check in result["checks"]))


if __name__ == "__main__":
    unittest.main()
