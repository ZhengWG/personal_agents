import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from pipeline import tasks, verify


class VerifyTests(unittest.TestCase):
    def setUp(self):
        # Global Git tracing records asynchronously into .git and races cleanup.
        tracing = mock.patch.dict(os.environ, {"GIT_TRACE2_EVENT": "0"})
        tracing.start()
        self.addCleanup(tracing.stop)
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

    def test_clean_upstream_merge_cannot_publish_missing_annotation_import(self):
        serving = self.repo / "serving.py"
        original = (
            "from pathlib import Path as AnyRequest\n\n"
            "def legacy(request: AnyRequest):\n"
            "    return request\n\n\n"
            "class Serving:\n"
            "    def __init__(self, model):\n"
            "        self.model = model\n\n"
            "    def supported(self, model):\n"
            "        return model == self.model\n"
        )
        override = "\n    async def check(self, request: AnyRequest):\n        return request\n"
        serving.write_text(original)
        self.commit()
        common = self.git("rev-parse", "HEAD")
        serving.write_text(original + override)
        self.commit()
        ant = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "--detach", common)
        serving.write_text(original[original.index("class Serving:"):])
        self.commit()
        upstream = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "--detach", ant)
        self.git("-c", "core.hooksPath=/dev/null", "merge", "--no-edit", upstream)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.base = upstream

        remote = self.repo / "remote.git"
        subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
        self.git("remote", "add", "ant", str(remote))
        self.git("push", "-q", "ant", common + ":refs/heads/public_tracker")
        config = {"ant_remote": "ant", "worktree": str(self.repo)}
        task = {"push": {"enabled": True, "after_resolve": True, "ref": "public_tracker"}}
        broken = self.verify()
        broken["status"] = "clean"
        self.assertFalse(broken["verified"])

        # Both automatic paths must keep the remote unchanged despite a clean merge.
        tasks.maybe_push(broken, task, config, {}, str(self.repo), True)
        self.assertFalse(broken["push"]["done"])
        session = {"state": "finished", "head": self.git("rev-parse", "HEAD"), "entry": broken}
        self.assertFalse(tasks.push_resolved(config, task, session, {}, True)["done"])
        self.assertEqual(self.git("ls-remote", "ant", "refs/heads/public_tracker").split()[0], common)

        serving.write_text("from pathlib import Path as AnyRequest\n\n" + serving.read_text())
        self.commit()
        fixed = self.verify()
        self.assertTrue(fixed["verified"], fixed["checks"])
        fixed["status"] = "clean"
        tasks.maybe_push(fixed, task, config, {}, str(self.repo), True)
        self.assertTrue(fixed["push"]["done"])
        self.assertEqual(self.git("ls-remote", "ant", "refs/heads/public_tracker").split()[0],
                         self.git("rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
