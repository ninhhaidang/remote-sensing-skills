#!/usr/bin/env python3
"""Create (or complete) an rs project skeleton. Safe to re-run: existing files
are never overwritten, except .rs/bin/ with --refresh-bin.

Usage (<skills> is the folder holding the installed rs-* skills, e.g. .agents/skills,
~/.claude/skills or the plugin's skills/; every rs skill must be installed there):
  python <skills>/rs-setup/scripts/rs_init.py --root PATH --name NAME \
      --sensors sar,multispectral --task segmentation \
      [--methods deep-learning --goal method --data-mode self-prepared --temporal series \
       --has-learning true] [--crs EPSG:32648] [--adopt] [--git] [--project-hooks] [--dry-run]

  Profile fields left out stay null; rs_check asks for them before the protocol is locked.
  goal, data_mode and temporal take a comma-separated list when more than one applies.
  --adopt keeps an existing codebase's own layout: only .rs/, docs/, experiments/, journal/
  and paper/ are added, and AGENTS.md describes running the project's own command.

  The agent rules go to AGENTS.md (read by most coding agents); CLAUDE.md gets a line importing
  it (@AGENTS.md) for Claude Code. A project whose AGENTS.md or CLAUDE.md already holds the rs
  block keeps it.

  python <skills>/rs-setup/scripts/rs_init.py --root PATH --refresh-bin
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
import rslib  # noqa: E402

SKILLS_ROOT = _here.parents[1]  # the folder holding all rs-* skills, whatever the harness calls it
PLUGIN_ROOT = _here.parents[2]  # only a Claude Code plugin install has hooks/ here
ASSETS = _here.parent / "assets"
BLOCK = "<!-- rs-skills:begin -->"
NO_HOOKS = ("--project-hooks needs the Claude Code plugin install or a clone of the repository (its "
            "hooks/ folder); a plain skills install has none, and works without hooks")

# runtime scripts copied into <project>/.rs/bin (source skill, file)
BIN_FILES = [
    ("rs-setup", "rslib.py"), ("rs-setup", "rs_check.py"), ("rs-setup", "rs_state.py"),
    ("rs-exp", "rs_run.py"), ("rs-track", "rs_ledger.py"), ("rs-log", "rs_journal.py"),
    ("rs-ask", "rs_status.py"), ("rs-ask", "rs_query.py"),
    ("rs-valid", "rs_accuracy.py"), ("rs-research", "rs_cite.py"),
]
HOOK_FILES = ["rs_guard.py", "session_start.py", "rs_prompt.py"]

DIRS = [
    ".rs/bin", "docs/research", "configs/data", "configs/method", "configs/exp",
    "src/rsproj/data", "src/rsproj/methods", "src/rsproj/validation", "src/rsproj/viz",
    "scripts", "notebooks/explore", "notebooks/analysis", "notebooks/figures", "tests",
    "data/raw", "data/proc", "data/stack", "data/ref", "experiments", "products",
    "journal", "paper/figures",
]
KEEP = ["configs/data", "configs/method", "configs/exp", "scripts", "notebooks/explore",
        "notebooks/analysis", "notebooks/figures", "data/raw", "data/proc", "data/stack",
        "data/ref", "products", "paper/figures", "docs/research", "tests"]
ADOPT_DIRS = [".rs/bin", "docs/research", "experiments", "journal", "paper/figures"]


class Plan:
    def __init__(self, dry):
        self.dry = dry
        self.log = []

    def mkdir(self, p):
        if not p.exists():
            self.log.append("mkdir  %s" % p)
            if not self.dry:
                p.mkdir(parents=True, exist_ok=True)

    def write(self, p, text, overwrite=False):
        if p.exists() and not overwrite:
            self.log.append("keep   %s" % p)
            return False
        self.log.append(("update " if p.exists() else "create ") + str(p))
        if not self.dry:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        return True

    def copy(self, src, dst):
        self.log.append("copy   %s" % dst)
        if not self.dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def yaml_list(csv):
    items = [x.strip() for x in csv.split(",") if x.strip()]
    return "[%s]" % ", ".join(items)


def agents_md(name, adopt):
    """The AGENTS.md asset with the code-layout section that fits the project."""
    text = (ASSETS / "AGENTS.md").read_text(encoding="utf-8").replace("__NAME__", name)
    keep, drop = ("adopt", "standard") if adopt else ("standard", "adopt")
    text = re.sub(r"<!-- if:%s -->.*?<!-- end -->\n" % drop, "", text, flags=re.S)
    return re.sub(r"<!-- (if:%s|end) -->\n" % keep, "", text)


def build_config(a):
    text = (ASSETS / "config.yaml").read_text(encoding="utf-8")
    sets = {
        "name": a.name, "task": a.task, "goal": a.goal, "data_mode": a.data_mode,
        "temporal": a.temporal, "crs": a.crs, "track.primary_metric": a.primary_metric,
    }
    for k, v in sets.items():
        if v and "," in v and k in ("goal", "data_mode", "temporal"):
            text, _ = rslib.set_yaml_value(text, k, yaml_list(v))
        elif v:
            text, _ = rslib.set_yaml_value(text, k, rslib._yaml_scalar_text(v))
    if a.sensors:
        text, _ = rslib.set_yaml_value(text, "sensors", yaml_list(a.sensors))
    if a.methods:
        text, _ = rslib.set_yaml_value(text, "methods", yaml_list(a.methods))
    if a.has_learning is not None:
        text, _ = rslib.set_yaml_value(text, "has_learning", a.has_learning)
    return text


def copy_bin(root, P, with_hooks):
    for skill, fname in BIN_FILES:
        src = SKILLS_ROOT / skill / "scripts" / fname
        if not src.exists():
            raise rslib.RSError("%s is missing: install every rs-* skill side by side in %s "
                                "(rs-setup copies scripts from the others)" % (src, SKILLS_ROOT))
        P.copy(src, root / ".rs" / "bin" / fname)
    if with_hooks:
        if not (PLUGIN_ROOT / "hooks").is_dir():
            raise rslib.RSError(NO_HOOKS)
        for fname in HOOK_FILES:
            P.copy(PLUGIN_ROOT / "hooks" / fname, root / ".rs" / "bin" / fname)
    P.write(root / ".rs" / "bin" / "VERSION", "remote-sensing-skills %s\n" % rslib.VERSION, overwrite=True)
    # where the skills live, so rs_status.py can say when they were upgraded and .rs/bin is stale
    P.write(root / ".rs" / "bin" / "SOURCE", "%s\n" % SKILLS_ROOT, overwrite=True)


def write_project_hooks(root, P):
    p = root / ".claude" / "settings.json"
    settings = {}
    if p.exists():
        settings = json.loads(p.read_text(encoding="utf-8"))
    hooks = settings.setdefault("hooks", {})
    guard = 'python3 "$CLAUDE_PROJECT_DIR/.rs/bin/rs_guard.py"'
    start = 'python3 "$CLAUDE_PROJECT_DIR/.rs/bin/session_start.py"'
    prompt = 'python3 "$CLAUDE_PROJECT_DIR/.rs/bin/rs_prompt.py"'
    def has(event, cmd):
        return any(h.get("command") == cmd for g in hooks.get(event, []) for h in g.get("hooks", []))
    if not has("SessionStart", start):
        hooks.setdefault("SessionStart", []).append({"hooks": [{"type": "command", "command": start}]})
    if not has("UserPromptSubmit", prompt):
        hooks.setdefault("UserPromptSubmit", []).append({"hooks": [{"type": "command", "command": prompt}]})
    if not has("PreToolUse", guard):
        hooks.setdefault("PreToolUse", []).append({
            "matcher": "Write|Edit|MultiEdit|NotebookEdit|Bash",
            "hooks": [{"type": "command", "command": guard}]})
    P.write(p, json.dumps(settings, indent=2) + "\n", overwrite=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--name")
    ap.add_argument("--sensors", help="comma-separated, e.g. sar,multispectral")
    ap.add_argument("--methods", help="comma-separated, e.g. deep-learning")
    # values the skills branch on are listed in rslib.ENUMS; others are allowed (rs_check warns)
    ap.add_argument("--task")
    ap.add_argument("--goal")
    ap.add_argument("--data-mode")
    ap.add_argument("--temporal")
    ap.add_argument("--has-learning", choices=["true", "false"])
    ap.add_argument("--crs")
    ap.add_argument("--primary-metric")
    ap.add_argument("--adopt", action="store_true",
                    help="existing codebase: add only the rs folders, keep its own layout")
    ap.add_argument("--git", action="store_true", help="git init if not a repository")
    ap.add_argument("--project-hooks", action="store_true",
                    help="Claude Code: also install the hooks in .claude/settings.json, for use "
                         "without the plugin (run from the plugin or a repository clone)")
    ap.add_argument("--refresh-bin", action="store_true", help="only re-copy .rs/bin from the plugin")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    root = Path(a.root).resolve()
    P = Plan(a.dry_run)
    if a.project_hooks and not (PLUGIN_ROOT / "hooks").is_dir():
        raise rslib.RSError(NO_HOOKS)  # before anything is written, so no half-made project is left
    if a.refresh_bin:
        if not (root / ".rs" / "state.yaml").exists():
            raise rslib.RSError("%s is not an rs project" % root)
        copy_bin(root, P, (root / ".rs" / "bin" / "rs_guard.py").exists())
        print("\n".join(P.log))
        return 0

    existing = (root / ".rs" / "config.yaml").exists()
    if not existing and not a.name:
        a.name = root.name
    for d in ADOPT_DIRS if a.adopt else DIRS:
        P.mkdir(root / d)
    for d in KEEP:
        if a.adopt and d not in ADOPT_DIRS:
            continue
        if not any((root / d).iterdir()) if (root / d).exists() else True:
            P.write(root / d / ".gitkeep", "")
    for pkg in [] if a.adopt else ["src/rsproj", "src/rsproj/data", "src/rsproj/methods",
                                   "src/rsproj/validation", "src/rsproj/viz"]:
        P.write(root / pkg / "__init__.py", "")

    if existing:
        P.log.append("keep   %s (already set up; edit it directly)" % (root / ".rs/config.yaml"))
    else:
        P.write(root / ".rs" / "config.yaml", build_config(a))
    state = (ASSETS / "state.yaml").read_text(encoding="utf-8")
    ts = rslib.now_iso()
    state = state.replace("created: null", "created: %s" % rslib._yaml_scalar_text(ts)).replace(
        "updated: null", "updated: %s" % rslib._yaml_scalar_text(ts))
    P.write(root / ".rs" / "state.yaml", state)

    apath, cpath = root / "AGENTS.md", root / "CLAUDE.md"
    acur = apath.read_text(encoding="utf-8") if apath.exists() else ""
    ccur = cpath.read_text(encoding="utf-8") if cpath.exists() else ""
    if BLOCK in acur or BLOCK in ccur:
        P.log.append("keep   %s (already holds the rs rules)" % (apath if BLOCK in acur else cpath))
    else:
        block = agents_md(a.name or root.name, a.adopt)
        P.write(apath, (acur.rstrip() + "\n\n" + block) if acur else block, overwrite=True)
        if "@AGENTS.md" not in ccur:  # Claude Code reads CLAUDE.md, and imports what it names
            P.write(cpath, (ccur.rstrip() + "\n\n@AGENTS.md\n") if ccur else "@AGENTS.md\n", overwrite=True)

    gi = root / ".gitignore"
    want = (ASSETS / "gitignore").read_text(encoding="utf-8")
    if gi.exists():
        cur = gi.read_text(encoding="utf-8")
        missing = [l for l in want.splitlines() if l and not l.startswith("#") and l not in cur.splitlines()]
        if missing:
            P.write(gi, cur.rstrip() + "\n\n# remote-sensing-skills\n" + "\n".join(missing) + "\n",
                    overwrite=True)
    else:
        P.write(gi, want)

    copy_bin(root, P, a.project_hooks)
    if a.project_hooks:
        write_project_hooks(root, P)

    if a.dry_run:
        print("\n".join(P.log))
        print("(dry run: nothing written)")
        return 0

    if a.git and not (root / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=root)
        P.log.append("git init")

    if not existing:
        cfg = rslib.load_config(root)
        def v(k):
            x = cfg.get(k)
            return (", ".join(x) if isinstance(x, list) else rslib.fmt(x)) or "not set yet"
        rslib.append_journal(root, "decision", "Project set up: %s. Sensors %s; methods %s; task %s; "
                             "goal %s; data %s; temporal %s; learning %s." % tuple(
                                 v(k) for k in ("name", "sensors", "methods", "task", "goal",
                                                "data_mode", "temporal", "has_learning")),
                             refs=["setup"])
    else:
        rslib.rebuild_journal_index(root)
    subprocess.run([sys.executable, str(root / ".rs" / "bin" / "rs_ledger.py"), "build", "--quiet"],
                   cwd=root, check=False)
    print("\n".join(l.replace(str(root) + os.sep, "") for l in P.log if not l.startswith("keep")))
    print()
    chk = subprocess.run([sys.executable, str(root / ".rs" / "bin" / "rs_check.py"), "setup"],
                         cwd=root)
    return chk.returncode


if __name__ == "__main__":
    rslib.cli(main)
