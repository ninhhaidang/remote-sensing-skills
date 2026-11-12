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
    try:  # .rs/bin is a copy of the plugin's scripts; say when it is from another version
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                               ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            plugin = "remote-sensing-skills %s" % json.load(f)["version"]
        with open(os.path.join(root, ".rs", "bin", "VERSION"), encoding="utf-8") as f:
            installed = f.read().strip()
        if installed != plugin:
            print(".rs/bin is from %s but the plugin is %s: refresh it with rs_init.py --root . "
                  "--refresh-bin (see /rs-setup)." % (installed, plugin))
    except (OSError, ValueError, KeyError):
        pass  # copied into a project (--project-hooks), or no VERSION file
    print("Before other work, answer from this status or run /rs-ask. "
          "Use .rs/bin scripts for runs, ledger, journal and state.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
