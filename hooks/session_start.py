#!/usr/bin/env python3
"""SessionStart hook: if the session opens inside an rs project, print a short
status so the agent starts with the current state. Prints nothing elsewhere."""
import json
import os
import subprocess
import sys


def find_root(p):
    p = os.path.abspath(p)
    while True:
        if os.path.isfile(os.path.join(p, ".rs", "state.yaml")):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            return None
        p = parent


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    root = find_root(data.get("cwd") or os.getcwd())
    if not root:
        return 0
    status = os.path.join(root, ".rs", "bin", "rs_status.py")
    print("remote-sensing-skills project detected at %s." % root)
    if os.path.isfile(status):
        try:
            out = subprocess.run([sys.executable, status, "--brief"], cwd=root,
                                 capture_output=True, text=True, timeout=15)
            print(out.stdout.strip() or out.stderr.strip())
        except Exception as e:  # never break session start
            print("(status unavailable: %s)" % e)
    print("Before other work, answer from this status or run /rs-ask. "
          "Use .rs/bin scripts for runs, ledger, journal and state.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
