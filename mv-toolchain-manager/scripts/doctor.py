#!/usr/bin/env python3
"""Read-only, stdlib-only project/environment diagnostics.

--profile selects the command and project-file closed sets:
  toolchain  本机工具链可用性与项目版本声明探测（mv-toolchain-manager 用）
  delivery   交付宿主 Git/SSH 与交付文件探测（mv-delivery-engineering 用）
Diagnostic, not a gate: always exits 0.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

PROFILES = {
    "toolchain": {
        "commands": ("git", "ssh", "gh", "gitleaks", "trivy", "node", "java", "mvn",
                     "gradle", "python", "npm", "pnpm", "yarn", "uv"),
        "checks": {
            "git": ("git", "--version"),
            "gh": ("gh", "--version"),
            "node": ("node", "--version"),
            "java": ("java", "-version"),
            "maven": ("mvn", "--version"),
            "gradle": ("gradle", "--version"),
            "python": ("python", "--version"),
            "npm": ("npm", "--version"),
            "pnpm": ("pnpm", "--version"),
            "yarn": ("yarn", "--version"),
            "uv": ("uv", "--version"),
        },
        "files": ("pom.xml", "build.gradle", "build.gradle.kts", "package.json",
                  ".nvmrc", ".java-version", ".python-version"),
    },
    "delivery": {
        # 部署宿主只需 Git 与 SSH 客户端;Docker/Compose 在目标服务器侧,由 deploy-preflight.sh 经 SSH 校验。
        "commands": ("git", "ssh", "scp"),
        "checks": {
            "git": ("git", "--version"),
            "ssh": ("ssh", "-V"),
        },
        "files": ("compose.delivery.yml", ".dockerignore", ".env.dev", ".env.prod"),
    },
}


def _resolve_command(cmd):
    """Resolve the executable; Windows .cmd/.bat wrappers must run through cmd.exe.

    Arguments stay as a list (no shell=True, no string concatenation), so values
    are quoted by subprocess.list2cmdline and cannot inject extra commands.
    """
    resolved = shutil.which(cmd[0])
    if not resolved:
        return None
    if os.name == 'nt' and Path(resolved).suffix.lower() in ('.cmd', '.bat'):
        comspec = shutil.which('cmd.exe') or os.environ.get('COMSPEC') or 'cmd.exe'
        return [comspec, '/d', '/s', '/c', 'call', resolved, *cmd[1:]]
    return [resolved, *cmd[1:]]


def version(*cmd):
    command = _resolve_command(cmd)
    if not command:
        return {"ok": False, "detail": "not available"}
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=8)
        detail = (p.stdout or p.stderr).strip().splitlines()
        return {"ok": p.returncode == 0, "detail": (detail[0][:160] if detail else "")}
    except (OSError, subprocess.TimeoutExpired):
        return {"ok": False, "detail": "not available"}


def recommendations(profile, commands, project):
    notes = []
    if profile == "toolchain" and not commands["gh"]["available"]:
        notes.append("Install/authenticate gh only if GitHub PR workflow is wanted")
    if profile == "delivery":
        if not commands["ssh"]["available"]:
            notes.append("Delivery targets are reached over SSH; install an OpenSSH client")
        if not project[".dockerignore"]:
            notes.append("Add .dockerignore before container delivery")
    return notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--profile", choices=sorted(PROFILES), required=True)
    args = ap.parse_args()
    spec = PROFILES[args.profile]
    root = Path(args.project).resolve()
    commands = {key: {"available": shutil.which(key) is not None}
                for key in spec["commands"]}
    checks = {name: version(*cmd) for name, cmd in spec["checks"].items()}
    project = {name: (root / name).exists() for name in spec["files"]}
    result = {"profile": args.profile, "project": str(root), "commands": commands,
              "checks": checks, "files": project,
              "recommendations": recommendations(args.profile, commands, project)}
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("Skills doctor (%s):" % args.profile, root)
        for key, value in checks.items():
            print("  %s: %s - %s" % (key, "PASS" if value["ok"] else "MISSING", value["detail"]))
        for item in result["recommendations"]:
            print("  NOTE:", item)
    return 0  # Diagnostic, not a gate.


if __name__ == "__main__":
    raise SystemExit(main())
