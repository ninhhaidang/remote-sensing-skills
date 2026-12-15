#!/usr/bin/env python3
"""Create, run and close experiment runs. Each run is experiments/NNN-slug/.

Usage:
  rs_run.py new --slug NAME --parent NNN --change key=value --code H1 [--why TEXT]
  rs_run.py new --slug NAME --kind baseline --from configs/exp/base.yaml --code B1
  rs_run.py new --slug NAME --parent NNN --kind bundle --change a=1 --change b=2 --why TEXT --code H2
  rs_run.py new --slug NAME --parent NNN --kind repeat --code B1 --why "noise estimate"
  rs_run.py new --slug NAME [--kind probe] [--parent NNN | --from FILE] [--change ...] --why TEXT
            (without --code and --kind, a run is a probe)
  rs_run.py new --slug NAME --kind process [--parent NNN | --from FILE] [--change ...] [--why TEXT]
  --change +key=value adds a key the parent config does not have yet
  rs_run.py sweep --slug NAME --parent NNN --param key --values a,b,c [--code H1] [--why TEXT]
            (without --code, every value is a probe)
  rs_run.py exec NNN [--metrics FILE] -- python scripts/run.py --run-dir {run_dir}
  rs_run.py start NNN [--command TEXT]       (when the run is launched some other way)
  rs_run.py finish NNN --status done|failed|aborted [--metrics FILE] [--note TEXT]
  rs_run.py list | show NNN | diff NNN MMM

Kinds:
  baseline  root run, no parent, from a config file; code must be a B code
  single    one parent, exactly one changed parameter (default when --parent is given)
  sweep     one parameter, several values; created with the sweep command
  bundle    several changes at once; --why required
  repeat    same config as the parent (new seed); used to estimate noise
  probe     exploratory; --why required; excluded from comparisons and best-run tables
  process   produces data or products (preprocessing, InSAR, map export); done without
            metrics.json; needs no plan; excluded from comparisons

Placeholders in exec commands: {run_dir} {config} {id}, and {key.path} for any value in
the run's config.yaml (e.g. --lr {train.lr}), so a script with its own command-line options
runs unchanged. The command also gets RS_RUN_DIR, RS_RUN_ID and RS_CONFIG in its environment.
--metrics FILE copies a metrics file the command wrote elsewhere into the run folder.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    for _s in ("rs-setup", "rs-track", "rs-log"):
        sys.path.insert(0, str(_here.parents[1] / _s / "scripts"))
import rslib  # noqa: E402
import rs_check  # noqa: E402
import rs_ledger  # noqa: E402

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,48}$")


def next_num(root):
    dirs = rslib.run_dirs(root)
    return (int(rslib.RUN_DIR_RE.match(dirs[-1].name).group(1)) + 1) if dirs else 0


def parse_change(s):
    if "=" not in s:
        raise rslib.RSError("--change must look like key.path=value, got %r" % s)
    k, v = s.split("=", 1)
    k, v = k.strip(), v.strip()
    if not k:
        raise rslib.RSError("empty key in --change %r" % s)
    return k, v


def apply_changes(text, changes):
    out = []
    for k, raw in changes:
        new = rslib.parse_scalar(raw)
        if isinstance(new, float) and new == new and abs(new) != float("inf"):
            raw = rslib.yaml_float(new)  # '3e-4' would reach a PyYAML reader as a string
        if k.startswith("+"):  # explicit, so a typo in an existing key is still refused
            k, old = k[1:], None
            text = rslib.add_yaml_key(text, k, raw)
            out.append({"param": k, "old": old, "new": new, "added": True})
            continue
        try:
            text, old = rslib.set_yaml_value(text, k, raw)
        except rslib.RSError as e:
            if "not found" in str(e):
                raise rslib.RSError("%s. If it is a new setting, add it with --change +%s=%s" % (e, k, raw))
            raise
        if old == new:
            raise rslib.RSError("--change %s=%s does not change anything (already %s)" % (k, raw, rslib.fmt(old)))
        out.append({"param": k, "old": old, "new": new})
    return text, out


def check_ready(root, kind):
    if kind == "process":
        return  # producing data or products needs no plan
    F = rs_check.run_checks(root, "exp")
    if not F.blocked and rslib.load_state(root).get("stage") in ("research", "setup", "plan", "data"):
        rslib.update_state(root, stage="exp")
        print("stage → exp")
    if F.blocked:
        msgs = ["%s → %s" % (m, f) for l, m, f in F.items if l == "missing"]
        if kind == "probe":  # a probe needs none of it; rs_check.py exp lists what coded runs wait for
            print("note: %d item(s) still missing for coded runs (rs_check.py exp); a probe needs none"
                  % len(msgs))
        else:
            raise rslib.RSError("not ready for experiments (rs_check exp):\n  " + "\n  ".join(msgs))


def validate_code(root, kind, code):
    if kind in rslib.FREE_KINDS and not code:
        return
    if not code:
        raise rslib.RSError("--code is required (a plan code from docs/protocol.md such as H1, B1, A1)")
    codes = rslib.protocol_codes(root)
    if code not in codes:
        raise rslib.RSError("code %s is not in docs/protocol.md (codes: %s)" % (code, ", ".join(codes) or "none"))
    if kind == "baseline" and not code.startswith("B"):
        raise rslib.RSError("a baseline run needs a B code, got %s" % code)


def find_duplicate(root, parent_id, changes):
    want = sorted((c["param"], repr(c["new"])) for c in changes)
    for r in rslib.load_runs(root):
        info = r["run"]
        if info.get("parent") == parent_id and r["status"] != "failed" and want and \
                sorted((c["param"], repr(c["new"])) for c in info.get("changes") or []) == want:
            return r["name"]
    return None


def create_run(root, slug, kind, parent, src_file, changes_raw, code, why, seeds, sweep=None,
               allow_duplicate=False, quiet=False):
    if not SLUG_RE.match(slug):
        raise rslib.RSError("slug must be lowercase letters, digits, '.', '_' or '-' (max 49 chars)")
    if kind not in rslib.RUN_KINDS:
        raise rslib.RSError("kind must be one of %s" % ", ".join(rslib.RUN_KINDS))
    if kind in ("bundle", "probe", "repeat") and not (why or "").strip():
        raise rslib.RSError("--why is required for a %s run" % kind)
    parent_dir = rslib.resolve_run(root, parent) if parent else None
    if kind == "baseline":
        if parent_dir:
            raise rslib.RSError("a baseline run has no parent")
        if not src_file:
            raise rslib.RSError("a baseline run needs --from <config file>")
    elif kind not in rslib.FREE_KINDS and not parent_dir:
        raise rslib.RSError("a %s run needs --parent" % kind)
    if kind in rslib.FREE_KINDS and not parent_dir and not src_file:
        raise rslib.RSError("a %s run needs --parent or --from" % kind)
    n = len(changes_raw)
    if kind in ("single", "sweep") and n != 1:
        raise rslib.RSError("a %s run changes exactly one parameter (got %d). Use --kind bundle "
                            "with --why for several changes" % (kind, n))
    if kind == "bundle" and n < 2:
        raise rslib.RSError("a bundle run has two or more changes")
    if kind == "repeat" and n:
        raise rslib.RSError("a repeat run has no changes (it re-runs the parent with a new seed)")
    validate_code(root, kind, code)

    if parent_dir:
        src = parent_dir / "config.yaml"
        if not src.exists():
            raise rslib.RSError("parent %s has no config.yaml" % parent_dir.name)
        prec = rslib.load_run(root, parent_dir)
        if prec["status"] != "done" and kind not in rslib.FREE_KINDS:
            print("warning: parent %s is '%s', not done; comparisons will be empty until it is" % (
                parent_dir.name, prec["status"]))
    else:
        src = (Path(root) / src_file)
        if not src.exists():
            raise rslib.RSError("config file not found: %s" % src_file)
    text, changes = apply_changes(src.read_text(encoding="utf-8"), changes_raw)
    pid = ("%03d" % rslib.run_num(parent_dir.name)) if parent_dir else None
    if kind != "repeat" and not allow_duplicate:
        dup = find_duplicate(root, pid, changes)
        if dup:
            raise rslib.RSError("run %s already applies the same change to the same parent. "
                                "Use --kind repeat for a noise estimate, or --allow-duplicate" % dup)

    num = next_num(root)
    rid = "%03d" % num
    d = rslib.experiments_dir(root) / ("%s-%s" % (rid, slug))
    d.mkdir(parents=True)
    (d / "config.yaml").write_text(text, encoding="utf-8")
    info = {
        "id": rid, "name": d.name, "slug": slug, "parent": pid, "kind": kind, "code": code,
        "why": (why or "").strip() or None, "changes": changes, "sweep": sweep,
        "config_source": str(src.relative_to(root)) if src.is_absolute() else str(src),
        "seeds": seeds, "status": "planned", "created": rslib.now_iso(), "started": None,
        "finished": None, "compute_hours": None, "command": None,
        "git": rslib.git_info(root), "note": None,
    }
    rslib.write_json(d / "run.json", info)
    desc = "Created %s (%s%s)" % (d.name, kind, (", " + code) if code else "")
    if pid:
        desc += " from %s" % parent_dir.name
    else:
        desc += " from %s" % info["config_source"]
    if changes:
        desc += ": " + rslib.change_label(info)
    if info["why"]:
        desc += ". Why: " + info["why"]
    rslib.append_journal(root, "run", desc + ".", refs=[rid] + ([pid] if pid else []))
    if not quiet:
        print(desc)
        print("run dir: %s" % d.relative_to(root))
    return d


def cmd_new(root, a):
    if not a.kind and not a.code:
        kind = "probe"  # exploration needs no plan; probes never count as evidence
        print("no plan code: creating a probe (exploration; left out of comparisons and the paper)")
    else:
        kind = a.kind or ("single" if a.parent else "baseline")
    check_ready(root, kind)
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else None
    create_run(root, a.slug, kind, a.parent, a.from_file, [parse_change(c) for c in a.change or []],
               a.code, a.why, seeds, allow_duplicate=a.allow_duplicate)
    rs_ledger.build(root, quiet=True)
    return 0


def cmd_sweep(root, a):
    kind = "sweep" if a.code else "probe"
    check_ready(root, kind)
    values = [v.strip() for v in a.values.split(",") if v.strip()]
    if len(values) < 2:
        raise rslib.RSError("a sweep needs at least two values")
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else None
    # check every value before creating anything, so a bad value cannot leave half a sweep
    parent_dir = rslib.resolve_run(root, a.parent)
    if (parent_dir / "config.yaml").exists():
        text = (parent_dir / "config.yaml").read_text(encoding="utf-8")
        seen = []
        for v in values:
            _, ch = apply_changes(text, [(a.param, v)])
            dup = find_duplicate(root, "%03d" % rslib.run_num(parent_dir.name), ch)
            if dup or ch[0]["new"] in seen:
                raise rslib.RSError("sweep value %s is already covered%s; drop it from --values" % (
                    v, (" by run %s" % dup) if dup else " (listed twice)"))
            seen.append(ch[0]["new"])
    sweep_id = "S%03d" % next_num(root)
    made = []
    for v in values:
        safe = re.sub(r"[^a-z0-9._-]", "-", v.lower())
        d = create_run(root, ("%s-%s" % (a.slug, safe))[:49].rstrip("-"), kind, a.parent, None,
                       [(a.param, v)], a.code, a.why or "sweep over %s" % a.param, seeds,
                       sweep=sweep_id, quiet=True)
        made.append(d.name)
    rs_ledger.build(root, quiet=True)
    print("sweep %s over %s: %s" % (sweep_id, a.param, ", ".join(made)))
    return 0


def load_info(root, ref):
    d = rslib.resolve_run(root, ref)
    info = rslib.read_json(d / "run.json")
    if info is None:
        raise rslib.RSError("%s has no run.json (not created with rs_run.py)" % d.name)
    return d, info


def read_metrics(d):
    """metrics.json of a run as a dict ({} when absent). A half-written file is a user-facing error."""
    try:
        m = rslib.read_json(d / "metrics.json", {})
    except ValueError as e:
        raise rslib.RSError("%s/metrics.json is not valid JSON (%s)" % (d.name, e))
    if not isinstance(m, dict):
        raise rslib.RSError("%s/metrics.json must be a JSON object" % d.name)
    return m


def do_start(root, d, info, command):
    if info["status"] not in ("planned",):
        raise rslib.RSError("%s is '%s'; only planned runs can start. Create a new run instead "
                            "of re-running" % (d.name, info["status"]))
    info.update(status="running", started=rslib.now_iso(), command=command,
                git_at_start=rslib.git_info(root))
    rslib.write_json(d / "run.json", info)


def import_metrics(d, src, since=None):
    """Copy a metrics file the run's command wrote elsewhere into the run folder. With `since`
    (the start time), a file not written during the run is refused: it is an earlier run's."""
    src = Path(src)
    if not src.is_file():
        raise rslib.RSError("metrics file %s not found" % src)
    if since is not None and src.stat().st_mtime < since - 2:  # 2 s: coarse file-system clocks
        raise rslib.RSError("metrics file %s was not written by this run (it predates the start); "
                            "make the command write it fresh, e.g. under {run_dir}" % src)
    try:
        if not isinstance(json.loads(src.read_text(encoding="utf-8")), dict):
            raise ValueError("not a JSON object")
    except ValueError as e:
        raise rslib.RSError("%s is not a JSON metrics object (%s)" % (src, e))
    shutil.copyfile(src, d / "metrics.json")


def do_finish(root, d, info, status, note):
    if info["status"] not in ("planned", "running"):
        raise rslib.RSError("%s is already '%s'" % (d.name, info["status"]))
    m = d / "metrics.json"
    if status == "done" and info.get("kind") == "process" and not m.exists():
        pass  # a processing run's output is data or a product, not metrics
    elif status == "done":
        if not m.exists():
            raise rslib.RSError("%s/metrics.json is missing; a run is done only when its evaluate "
                                "step wrote metrics. Use --status failed otherwise" % d.name)
        split, summ = rslib.summarize_metrics(read_metrics(d))
        if not summ:
            raise rslib.RSError("%s/metrics.json has no numeric metrics" % d.name)
        if split == "test":
            raise rslib.RSError("metrics.json is on the test split. Validation metrics go in "
                                "metrics.json; the test set is opened only with rs_state.py open-test")
    fin = rslib.now_iso()
    hours = info.get("compute_hours")
    try:
        mj = read_metrics(d)
    except rslib.RSError as e:  # a failed or aborted run may leave a broken file; still close it
        mj, note = {}, "%s%s" % ((note + "; ") if note else "", e)
    if rslib.is_num(mj.get("compute_hours")):
        hours = float(mj["compute_hours"])
    elif info.get("started"):
        import datetime
        t0 = datetime.datetime.fromisoformat(info["started"])
        t1 = datetime.datetime.fromisoformat(fin)
        hours = round((t1 - t0).total_seconds() / 3600.0, 4)
    info.update(status=status, finished=fin, compute_hours=hours, note=note or info.get("note"))
    if m.exists():  # lets rs_check notice a metrics file changed after the run closed
        info["metrics_sha256"] = rslib.sha256_file(m)
    rslib.write_json(d / "run.json", info)
    rows, meta = rs_ledger.build(root, quiet=True)
    row = next((r for r in rows if r["name"] == d.name), None)
    msg = "Finished %s: %s" % (d.name, status)
    if row and row.get("value") not in (None, ""):
        msg += "; %s %s" % (meta["primary"], rslib.fmt(row["value"]))
        if row.get("delta") not in (None, ""):
            msg += " (Δ %+.4g vs %s, %s)" % (row["delta"], row["parent"], row["verdict"])
    if note:
        msg += ". Note: %s" % note
    rslib.append_journal(root, "run", msg + ".", refs=[info["id"]])
    print(msg)
    due = rs_ledger.summary_due(root, rows)
    if due:
        print("Journal summary due (%d runs finished since the last one): write it (rs-log, "
              "summary) when convenient; it does not block the next run." % due)


def cmd_start(root, a):
    d, info = load_info(root, a.run)
    do_start(root, d, info, a.command_text)
    print("%s running" % d.name)
    return 0


def cmd_finish(root, a):
    d, info = load_info(root, a.run)
    if a.metrics and info["status"] in ("planned", "running"):  # a closed run keeps its metrics
        import_metrics(d, Path(root) / a.metrics)
    do_finish(root, d, info, a.status, a.note)
    return 0


def cmd_exec(root, a):
    d, info = load_info(root, a.run)
    cmd = list(a.command)
    if cmd and cmd[0].startswith("--metrics"):  # REMAINDER also takes options given after the run id
        a.metrics, cmd = (cmd[0][10:], cmd[1:]) if "=" in cmd[0] else (cmd[1], cmd[2:])
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        raise rslib.RSError("give the command after --, e.g. exec 7 -- python scripts/run.py --run-dir {run_dir}")
    rel = str(d.relative_to(root))
    subs = {"{run_dir}": rel, "{config}": rel + "/config.yaml", "{id}": info["id"]}
    cfg = rslib.load_yaml(d / "config.yaml") if (d / "config.yaml").exists() else {}
    cmd = [_sub(c, subs, cfg if isinstance(cfg, dict) else {}) for c in cmd]
    do_start(root, d, info, " ".join(cmd))
    env = dict(os.environ, RS_RUN_DIR=rel, RS_RUN_ID=info["id"], RS_CONFIG=rel + "/config.yaml")
    print("running %s: %s" % (d.name, " ".join(cmd)), flush=True)
    status, note, t0 = "failed", None, time.time()
    try:
        with open(d / "log.txt", "a", encoding="utf-8") as log:
            p = subprocess.Popen(cmd, cwd=root, env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in p.stdout:
                sys.stdout.write(line)
                log.write(line)
            rc = p.wait()
        if rc == 0 and a.metrics:
            try:
                import_metrics(d, Path(root) / a.metrics, since=t0)
            except rslib.RSError as e:
                note = str(e)
        if rc == 0 and ((d / "metrics.json").exists() or info.get("kind") == "process"):
            status = "done"
        elif rc == 0:
            note = note or "command exited 0 but wrote no metrics.json"
        else:
            note = "command exited with code %d (see log.txt)" % rc
    except KeyboardInterrupt:
        status, note = "aborted", "interrupted"
    except OSError as e:
        note = "could not start command: %s" % e
    info = rslib.read_json(d / "run.json")
    try:
        do_finish(root, d, info, status, note)
    except rslib.RSError as e:
        info = rslib.read_json(d / "run.json")
        do_finish(root, d, info, "failed", str(e))
    return 0 if status == "done" else 1


def _sub(s, subs, cfg):
    for k, v in subs.items():
        s = s.replace(k, v)

    def value(m):  # {train.lr} -> the run's value; anything that is not a config key stays as it is
        v = rslib.get_dotted(cfg, m.group(1), KeyError)
        if v is KeyError:
            return m.group(0)
        return v if isinstance(v, str) else json.dumps(v)
    return re.sub(r"\{([A-Za-z_][\w-]*(?:\.[\w-]+)*)\}", value, s)


def cmd_list(root, a):
    rows, meta = rs_ledger.build(root, quiet=True, write=False)
    if not rows:
        print("no runs yet")
        return 0
    print("%-28s %-6s %-8s %-4s %-8s %10s %10s  %s" % ("run", "parent", "kind", "code", "status",
                                                      meta["primary"] or "primary", "Δ", "change"))
    for r in rows:
        print("%-28s %-6s %-8s %-4s %-8s %10s %10s  %s" % (
            r["name"][:28], r["parent"] or "-", r["kind"], r["code"] or "-", r["status"],
            rslib.fmt(r["value"]), ("%+.4g" % r["delta"]) if r["delta"] not in (None, "") else "",
            r["change"]))
    return 0


def cmd_show(root, a):
    import json
    d, info = load_info(root, a.run)
    rec = rslib.load_run(root, d)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    if rec["val"]:
        print("\nvalidation metrics (%s):" % rec["split"])
        for k, v in rec["val"].items():
            print("  %-16s %s%s (n=%d)" % (k, rslib.fmt(v["mean"]),
                                          (" ± " + rslib.fmt(v["std"])) if v["std"] is not None else "",
                                          v["n"]))
    print("\nsource: %s/run.json, %s/metrics.json" % (d.relative_to(root), d.relative_to(root)))
    return 0


def cmd_diff(root, a):
    da, db = rslib.resolve_run(root, a.a), rslib.resolve_run(root, a.b)
    ta = (da / "config.yaml").read_text(encoding="utf-8").splitlines(True)
    tb = (db / "config.yaml").read_text(encoding="utf-8").splitlines(True)
    out = list(difflib.unified_diff(ta, tb, da.name + "/config.yaml", db.name + "/config.yaml"))
    sys.stdout.write("".join(out) if out else "configs are identical\n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new")
    s.add_argument("--slug", required=True)
    s.add_argument("--parent")
    s.add_argument("--from", dest="from_file")
    s.add_argument("--change", action="append", help="key.path=value (repeatable)")
    s.add_argument("--kind", choices=[k for k in rslib.RUN_KINDS if k != "sweep"])
    s.add_argument("--code")
    s.add_argument("--why")
    s.add_argument("--seeds", help="comma-separated seeds the run script should use")
    s.add_argument("--allow-duplicate", action="store_true")
    s = sub.add_parser("sweep")
    s.add_argument("--slug", required=True)
    s.add_argument("--parent", required=True)
    s.add_argument("--param", required=True)
    s.add_argument("--values", required=True)
    s.add_argument("--code")
    s.add_argument("--why")
    s.add_argument("--seeds")
    s = sub.add_parser("exec")
    s.add_argument("run")
    s.add_argument("--metrics", help="metrics file the command writes outside the run folder")
    s.add_argument("command", nargs=argparse.REMAINDER)
    s = sub.add_parser("start")
    s.add_argument("run")
    s.add_argument("--command", dest="command_text", help="how the run was launched (recorded)")
    s = sub.add_parser("finish")
    s.add_argument("run")
    s.add_argument("--status", required=True, choices=["done", "failed", "aborted"])
    s.add_argument("--metrics", help="copy this metrics file into the run folder first")
    s.add_argument("--note")
    sub.add_parser("list")
    s = sub.add_parser("show")
    s.add_argument("run")
    s = sub.add_parser("diff")
    s.add_argument("a")
    s.add_argument("b")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    return {"new": cmd_new, "sweep": cmd_sweep, "exec": cmd_exec, "start": cmd_start,
            "finish": cmd_finish, "list": cmd_list, "show": cmd_show, "diff": cmd_diff}[a.cmd](root, a)


if __name__ == "__main__":
    rslib.cli(main)
