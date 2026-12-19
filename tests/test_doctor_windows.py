"""TOOL-01 regression tests: Windows .cmd/.bat wrapper execution without shell injection."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


DOCTOR_PATH = Path(__file__).resolve().parents[1] / "mv-toolchain-manager" / "scripts" / "doctor.py"
SPEC = importlib.util.spec_from_file_location("mv_doctor_under_test", DOCTOR_PATH)
doctor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(doctor)


class DoctorWindowsCommandTests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'Windows cmd wrapper command construction')
    def test_cmd_wrapper_resolves_through_cmd_exe_without_shell(self):
        def fake_which(name):
            return {
                "mvn": r"C:\Tools\Apache Maven 3.9\bin\mvn.CMD",
                "cmd.exe": r"C:\Windows\System32\cmd.exe",
            }.get(name)

        completed = subprocess.CompletedProcess([], 0, "Apache Maven 3.9.0\n", "")
        with patch.object(doctor.shutil, "which", side_effect=fake_which), \
                patch.object(doctor.subprocess, "run", return_value=completed) as run:
            result = doctor.version("mvn", "--version")
        self.assertEqual(result, {"ok": True, "detail": "Apache Maven 3.9.0"})
        command = run.call_args.args[0]
        self.assertEqual(command, [
            r"C:\Windows\System32\cmd.exe", "/d", "/s", "/c", "call",
            r"C:\Tools\Apache Maven 3.9\bin\mvn.CMD", "--version",
        ])
        self.assertNotIn("shell", run.call_args.kwargs)

    @unittest.skipUnless(os.name == 'nt', 'Windows cmd wrapper command construction')
    def test_cmd_wrapper_keeps_arguments_separate_and_rejects_injection(self):
        def fake_which(name):
            return {
                "pnpm": r"C:\Tools\a & b\pnpm.cmd",
                "cmd.exe": r"C:\Windows\System32\cmd.exe",
            }.get(name)

        completed = subprocess.CompletedProcess([], 0, "12.21.0\n", "")
        with patch.object(doctor.shutil, "which", side_effect=fake_which), \
                patch.object(doctor.subprocess, "run", return_value=completed) as run:
            result = doctor.version("pnpm", "--version", "&", "echo", "INJECTED")
        self.assertTrue(result["ok"])
        command = run.call_args.args[0]
        self.assertEqual(command[:6], [
            r"C:\Windows\System32\cmd.exe", "/d", "/s", "/c", "call",
            r"C:\Tools\a & b\pnpm.cmd",
        ])
        self.assertEqual(command[6:], ["--version", "&", "echo", "INJECTED"])
        self.assertNotIn("shell", run.call_args.kwargs)

    def test_missing_command_and_failure_are_negative(self):
        with patch.object(doctor.shutil, "which", return_value=None), \
                patch.object(doctor.subprocess, "run") as run:
            self.assertEqual(doctor.version("missing", "--version"), {"ok": False, "detail": "not available"})
            run.assert_not_called()
        with patch.object(doctor.shutil, "which", side_effect=lambda name: name), \
                patch.object(doctor.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "boom")):
            self.assertEqual(doctor.version("failing", "--version"), {"ok": False, "detail": "boom"})

    @unittest.skipUnless(os.name == "nt", "Windows batch wrapper integration test")
    def test_real_batch_wrapper_in_path_with_spaces_and_ampersand(self):
        with tempfile.TemporaryDirectory() as directory:
            tool_dir = Path(directory) / "tool & space"
            tool_dir.mkdir()
            wrapper = tool_dir / "mock-tool.cmd"
            wrapper.write_text("@echo off\r\necho MOCK-TOOL 1.2.3\r\nexit /b 0\r\n", encoding="utf-8")
            result = doctor.version(str(wrapper), "--version", "&", "echo", "INJECTED")
            self.assertEqual(result, {"ok": True, "detail": "MOCK-TOOL 1.2.3"})

    @unittest.skipUnless(os.name == "nt" and (os.environ.get("MV_RUN_REAL_DOCTOR") == "1"), "opt-in real doctor integration")
    def test_real_doctor_reports_windows_cmd_tools(self):
        completed = subprocess.run(
            [sys.executable, str(DOCTOR_PATH), "--profile", "toolchain", "--project", ".", "--json"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        data = json.loads(completed.stdout)
        for key in ("maven", "npm", "pnpm"):
            self.assertIn(key, data["checks"])
        if os.name == "nt":
            self.assertTrue(data["checks"]["maven"]["ok"] or data["commands"]["mvn"]["available"] is False,
                            data["checks"]["maven"])


if __name__ == "__main__":
    unittest.main()
