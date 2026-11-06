import json
import os
import pathlib
import subprocess
import tempfile
import unittest


REPO = pathlib.Path(__file__).resolve().parents[2]
FAKE_CODEX = '''#!/usr/bin/python3
import json, os, pathlib, sys, time

log = pathlib.Path(os.environ["CODEX_TEST_LOG"])
calls = log.read_text().splitlines() if log.exists() else []
with log.open("a") as out:
    out.write(json.dumps({"args": sys.argv[1:], "stdin": sys.stdin.read()}) + "\\n")
mode = os.environ["CODEX_TEST_MODE"]
if mode == "retry" and not calls:
    print("stream disconnected before completion", file=sys.stderr)
    sys.exit(1)
if mode == "limit":
    print("usage limit reached", file=sys.stderr)
    sys.exit(1)
if mode == "timeout":
    print("stream disconnected before completion", file=sys.stderr, flush=True)
    time.sleep(30)
print("stderr captured", file=sys.stderr)
print("OK")
'''


class CodexRunnerTests(unittest.TestCase):
    def run_driver(self, mode, secs=10):
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            cli = directory / "codex"
            cli.write_text(FAKE_CODEX)
            cli.chmod(0o755)
            log = directory / "calls.jsonl"
            env = dict(os.environ, PATH="/usr/bin:/bin:/usr/sbin:/sbin",
                       CODEX_TEST_LOG=str(log), CODEX_TEST_MODE=mode)
            script = '''
                set -uo pipefail
                # Avoid a GitHub request while loading the real launchd environment.
                curl() { print -rn -- 200; }
                source "$1/scripts/_env.sh"
                export PATH="$2:$PATH"
                # Skip only the retry delay; keep the watchdog's sleep real.
                sleep() { if [ "$1" = 60 ]; then return 0; fi; /bin/sleep "$@"; }
                run_codex "$3" 'Inspect "quoted text" and $literal; do not run tools.'
            '''
            proc = subprocess.run(
                ["/bin/zsh", "-f", "-c", script, "test", str(REPO), tmp, str(secs)],
                cwd=tmp, env=env, input="unrelated piped input", text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
            calls = [json.loads(line) for line in log.read_text().splitlines()]
            return proc, calls

    def test_noninteractive_invocation_from_clean_path(self):
        proc, calls = self.run_driver("success")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(calls), 1)
        args = calls[0]["args"]
        self.assertEqual(args[:12], ["--ask-for-approval", "never", "--search", "exec",
                                    "--sandbox", "danger-full-access", "--model", "gpt-6.1-sol",
                                    "--config", 'model_reasoning_effort="high"',
                                    "--cd", str(REPO)])
        self.assertIn('Inspect "quoted text" and $literal;', args[-1])
        self.assertEqual(calls[0]["stdin"], "")
        self.assertIn("stderr captured", proc.stdout)
        self.assertIn("OK", proc.stdout)

    def test_transient_failure_retries_once(self):
        proc, calls = self.run_driver("retry")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(calls), 2)
        self.assertIn("stream disconnected", proc.stdout)

    def test_usage_limit_is_not_retried(self):
        proc, calls = self.run_driver("limit")
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual(len(calls), 1)

    def test_watchdog_does_not_retry_even_after_network_error(self):
        proc, calls = self.run_driver("timeout", secs=1)
        self.assertEqual(proc.returncode, 137, proc.stderr)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
