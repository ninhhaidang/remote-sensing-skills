#!/usr/bin/env python3
"""UserPromptSubmit hook: when the user types /rs-lock plan|amend|test [arg] inside an rs project,
record their permit (python .rs/bin/rs_state.py permit ...). Only the user's own prompt reaches
this hook, so the agent cannot grant itself a lock. Prints nothing for any other prompt."""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from session_start import find_root  # noqa: E402

LOCK = re.compile(r"^\s*/(?:[\w.-]+:)?rs-lock\b[ \t]*(\S*)[ \t]*(.*)$", re.S)


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    m = LOCK.match(data.get("prompt") or "")
    if not m:
        return 0
    root = find_root(data.get("cwd") or os.getcwd())
    if not root:
        return 0
    action, arg = m.group(1).lower(), m.group(2).strip()
    if action not in ("plan", "amend", "test"):
        print("/rs-lock needs one of: plan, amend, test. No permit was recorded.")
        return 0
    try:
        r = subprocess.run([sys.executable, os.path.join(root, ".rs", "bin", "rs_state.py"),
                            "permit", action, arg], cwd=root, capture_output=True, text=True,
                           timeout=15)
        print((r.stdout or r.stderr).strip())
    except Exception as e:  # never block the user's prompt
        print("(could not record the /rs-lock permit: %s)" % e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
