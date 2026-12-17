#!/usr/bin/env python3
"""Run gh using the existing Git Credential Manager login, in process memory."""
import os
import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/github.py <gh arguments>", file=sys.stderr)
        return 2
    environment = os.environ.copy()
    environment.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    try:
        result = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            text=True, capture_output=True, env=environment, timeout=30,
        )
        credential = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
        token = credential.get("password")
        if result.returncode or not token:
            print("GitHub credential unavailable. Sign in through Git Credential Manager first.", file=sys.stderr)
            return 1
        environment["GH_TOKEN"] = token
        environment.pop("GITHUB_TOKEN", None)
        environment["GH_HOST"] = "github.com"
        environment["GH_PROMPT_DISABLED"] = "1"
        return subprocess.run(["gh", *sys.argv[1:]], env=environment).returncode
    except (OSError, subprocess.TimeoutExpired):
        print("Unable to start Git Credential Manager or GitHub CLI.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
