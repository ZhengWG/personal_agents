import json
import os
import pathlib
import subprocess
import tempfile
import unittest


REPO = pathlib.Path(__file__).resolve().parents[2]
FAKE_CLI = '''#!/usr/bin/python3
import json, os, pathlib, sys, time

log = pathlib.Path(os.environ["CODEX_TEST_LOG"])
calls = log.read_text().splitlines() if log.exists() else []
with log.open("a") as out:
    out.write(json.dumps({"cli": pathlib.Path(sys.argv[0]).name, "cwd": os.getcwd(), "args": sys.argv[1:], "stdin": sys.stdin.read()}) + "\\n")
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


class AgentRunnerTests(unittest.TestCase):
    def run_driver(self, mode, secs=10, flags=(), settings=None, config=""):
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            for name in ("codex", "claude"):
                cli = directory / name
                cli.write_text(FAKE_CLI)
                cli.chmod(0o755)
            config_file = directory / "runner.env"
            config_file.write_text(config)
            log = directory / "calls.jsonl"
            env = dict(os.environ, PATH="/usr/bin:/bin:/usr/sbin:/sbin",
                       CODEX_TEST_LOG=str(log), CODEX_TEST_MODE=mode,
                       AGENT_CONFIG_FILE=str(config_file))
            for key in ("AGENT_DRIVER", "AGENT_MODEL", "AGENT_EFFORT"):
                env.pop(key, None)
            env.update(settings or {})
            script = '''
                set -uo pipefail
                # Avoid a GitHub request while loading the real launchd environment.
                curl() { print -rn -- 200; }
                source "$1/scripts/_env.sh"
                export PATH="$2:$PATH"
                # Skip only the retry delay; keep the watchdog's sleep real.
                sleep() { if [ "$1" = 60 ]; then return 0; fi; /bin/sleep "$@"; }
                configure_agent "${@:4}" || exit $?
                print -r -- "remaining: ${AGENT_ARGS[*]}"
                run_agent "$3" 'Inspect "quoted text" and $literal; do not run tools.'
            '''
            proc = subprocess.run(
                ["/bin/zsh", "-f", "-c", script, "test", str(REPO), tmp, str(secs), *flags],
                cwd=tmp, env=env, input="unrelated piped input", text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
            calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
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

    def test_claude_receives_model_effort_and_shared_instructions(self):
        proc, calls = self.run_driver("success", flags=(
            "--driver", "claude", "--model", "opus", "--effort", "medium",
            "--fix", "9242", "--keep-pod"))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(calls[0]["cli"], "claude")
        self.assertEqual(calls[0]["cwd"], str(REPO))
        args = calls[0]["args"]
        self.assertEqual(args[:-1], ["--print", "--dangerously-skip-permissions",
                                    "--effort", "medium", "--model", "opus", "-p"])
        self.assertIn("Read AGENTS.md", args[-1])
        self.assertIn("remaining: --fix 9242 --keep-pod", proc.stdout)

    def test_claude_default_does_not_receive_codex_model(self):
        proc, calls = self.run_driver(
            "success", flags=("--driver", "claude"),
            settings={"AGENT_CODEX_DEFAULT_MODEL": "gpt-6.2-astra", "AGENT_CODEX_DEFAULT_EFFORT": "xhigh"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("--model", calls[0]["args"])
        self.assertEqual(calls[0]["args"][2:4], ["--effort", "high"])

    def test_command_defaults_are_used_after_local_options(self):
        settings = {"AGENT_CODEX_DEFAULT_MODEL": "gpt-6.2-astra", "AGENT_CODEX_DEFAULT_EFFORT": "xhigh"}
        proc, calls = self.run_driver("success", settings=settings)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("gpt-6.2-astra", calls[0]["args"])
        self.assertIn('model_reasoning_effort="xhigh"', calls[0]["args"])
        proc, calls = self.run_driver(
            "success", settings=settings, config="AGENT_MODEL=custom-model\nAGENT_EFFORT=medium\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("custom-model", calls[0]["args"])
        self.assertIn('model_reasoning_effort="medium"', calls[0]["args"])

    def test_environment_overrides_local_configuration(self):
        proc, calls = self.run_driver(
            "success", config="AGENT_DRIVER=claude\nAGENT_MODEL=opus\nAGENT_EFFORT=low\n",
            settings={"AGENT_DRIVER": "codex", "AGENT_MODEL": "custom-model", "AGENT_EFFORT": "high"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(calls[0]["cli"], "codex")
        self.assertIn("custom-model", calls[0]["args"])
        self.assertIn('model_reasoning_effort="high"', calls[0]["args"])

    def test_flags_override_environment_and_model_is_one_argument(self):
        model = "custom model; $literal"
        proc, calls = self.run_driver(
            "success", flags=("--model", model, "--effort", "low", "--since", "6mo"),
            settings={"AGENT_MODEL": "other-model", "AGENT_EFFORT": "high"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(model, calls[0]["args"])
        self.assertIn('model_reasoning_effort="low"', calls[0]["args"])
        self.assertIn("remaining: --since 6mo", proc.stdout)

    def test_local_configuration_selects_driver(self):
        proc, calls = self.run_driver(
            "success", config="AGENT_DRIVER=claude\nAGENT_MODEL=opus\nAGENT_EFFORT=low\n")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(calls[0]["cli"], "claude")
        self.assertIn("opus", calls[0]["args"])
        self.assertEqual(calls[0]["args"][2:4], ["--effort", "low"])

    def test_invalid_configuration_fails_before_running_cli(self):
        for flags in (("--driver", "invalid"), ("--effort", "invalid"),
                      ("--model",), ("--driver", "--model", "opus")):
            with self.subTest(flags=flags):
                proc, calls = self.run_driver("success", flags=flags)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertEqual(calls, [])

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
