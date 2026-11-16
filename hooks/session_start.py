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
    plugin_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
    try:  # .rs/bin is a copy of the plugin's scripts; bring it up to date when the plugin changed
        with open(os.path.join(plugin_root, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            plugin = "remote-sensing-skills %s" % json.load(f)["version"]
        with open(os.path.join(root, ".rs", "bin", "VERSION"), encoding="utf-8") as f:
            installed = f.read().strip()
        if installed != plugin:
            init = os.path.join(plugin_root, "skills", "rs-setup", "scripts", "rs_init.py")
            r = subprocess.run([sys.executable, init, "--root", root, "--refresh-bin"],
                               capture_output=True, text=True, timeout=15)
            if r.returncode == 0:
                print(".rs/bin refreshed: %s → %s." % (installed, plugin))
            else:
                print(".rs/bin is from %s but the plugin is %s, and refreshing failed: %s. Run "
                      "rs_init.py --root . --refresh-bin (see /rs-setup)." % (
                          installed, plugin, (r.stderr or r.stdout).strip()[-300:]))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        pass  # copied into a project (--project-hooks), or no VERSION file
    print("Tell the user in a few lines where the project stands and the suggested next step, then "
          "follow what they ask: pick the rs skill from their words (see rs-ask, Routing); they do "
          "not need to type commands. Use .rs/bin scripts for runs, ledger, journal and state.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
