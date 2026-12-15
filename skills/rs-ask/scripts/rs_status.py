#!/usr/bin/env python3
"""Project status: where the project stands and what to do next. Read-only.

Usage:
  python .rs/bin/rs_status.py           # full status
  python .rs/bin/rs_status.py --brief   # short form (session start)

Every line is tagged [recorded] (read from a file, source given) or
[inferred] (a rule-based suggestion from the recorded facts).
"""
import argparse
import re
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    for _s in ("rs-setup", "rs-track"):
        sys.path.insert(0, str(_here.parents[1] / _s / "scripts"))
import rslib  # noqa: E402
import rs_check  # noqa: E402
import rs_ledger  # noqa: E402


def collect(root):
    cfg = rslib.load_config(root)
    state = rslib.load_state(root)
    rows, meta = rs_ledger.build(root, quiet=True, write=False)
    entries = rslib.parse_journal(root)
    answered = {r for e in entries if e["kind"] == "answer" for r in e["refs"]}
    open_q = [e for e in entries if e["kind"] == "question" and e["id"] not in answered]
    stage = state.get("stage", "setup")
    nxt_step = {"research": "plan", "setup": "plan", "plan": "data", "data": "exp",
                "exp": "exp", "write": "write"}.get(stage, "exp")
    F = rs_check.run_checks(root, nxt_step)
    return cfg, state, rows, meta, entries, open_q, F, nxt_step


def next_steps(root, cfg, state, rows, meta, open_q, F, nxt_step):
    out = []
    locked, ok, msg = rslib.protocol_status(root, state)
    missing = [(m, f) for l, m, f in F.items if l == "missing"]
    if not rslib.protocol_path(root).exists():
        out.append("plan the study (rs-plan): draft docs/protocol.md; probes, data preparation and "
                   "early paper sections need not wait for it")
    elif not locked:
        out.append("finish the plan and ask the user to confirm the lock (rs_state.py ask plan)")
    elif not ok:
        out.append("protocol changed after locking: ask the user to confirm an amendment "
                   "(rs_state.py ask amend \"<reason>\")")
    elif missing:
        out.append("fix what blocks '%s': %s" % (nxt_step, "; ".join("%s → %s" % mf for mf in missing[:3])))
    running = [r for r in rows if r["status"] == "running"]
    if running:
        out.append("check running run(s): %s" % ", ".join(r["name"] for r in running))
    due = rs_ledger.summary_due(root, rows)
    if due:
        out.append("journal summary (rs-log): %d run(s) finished since the last one" % due)
    if locked and ok and not missing:
        codes = rslib.protocol_codes(root)
        done_codes = {r["code"] for r in rows if r["status"] == "done"}
        b_codes = [c for c in codes if c.startswith("B")]
        if b_codes and not (done_codes & set(b_codes)):
            out.append("run the baseline first (rs-exp): %s" % ", ".join(b_codes))
        else:
            todo = [c for c in codes if c not in done_codes]
            if todo:
                out.append("plan codes without a finished run (rs-exp): %s" % ", ".join(todo))
            elif rslib.profile_is(cfg, "goal", "application", "data-product") and not any(
                    p.is_file() and p.name != ".gitkeep" for p in (Path(root) / "products").rglob("*")):
                out.append("produce the map product (rs-map) and assess its accuracy (rs-valid)")
            else:
                out.append("all plan codes have runs: review REPORT.md; when results are final, write (rs-write)")
        if not meta["noise_cfg"].get(meta["primary"]) and not meta["repeat_noise"] and \
                any(r["status"] == "done" for r in rows):
            out.append("no noise estimate yet: add repeat runs of the baseline, at least 3 "
                       "(rs_run.py new --slug <name> --kind repeat --parent <baseline> --code <its B code> --why ...)")
        elif not meta["noise_cfg"].get(meta["primary"]) and \
                0 < meta["repeat_count"].get(meta["primary"], 0) < 3:
            out.append("the noise floor rests on %d repeat run(s): add repeats of the baseline to "
                       "reach 3 before trusting verdicts" % meta["repeat_count"][meta["primary"]])
    if open_q:
        out.append("open questions in the journal: %s" % ", ".join(e["id"] for e in open_q[:5]))
    return out


def stale_bin(root):
    """A line when the installed skills are a newer version than this project's .rs/bin."""
    try:  # SOURCE is written by rs_init.py: the folder the skills were installed in
        src = Path((Path(root) / ".rs" / "bin" / "SOURCE").read_text(encoding="utf-8").strip())
        lib = (src / "rs-setup" / "scripts" / "rslib.py").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r'^VERSION = "([^"]+)"', lib, re.M)
    if not m or m.group(1) == rslib.VERSION:
        return None
    return ("[inferred] .rs/bin is from %s but the installed skills are %s: refresh it first with "
            "python %s --root . --refresh-bin" % (rslib.VERSION, m.group(1),
                                                  src / "rs-setup" / "scripts" / "rs_init.py"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brief", action="store_true")
    ap.add_argument("--root")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    cfg, state, rows, meta, entries, open_q, F, nxt_step = collect(root)
    pm = meta["primary"]
    hib = meta["higher_is_better"]
    locked, ok, pmsg = rslib.protocol_status(root, state)
    L = [x for x in [stale_bin(root)] if x]
    goal = cfg.get("goal")
    L.append("[recorded] project %s — %s, goal %s; sensors %s; methods %s (.rs/config.yaml)" % (
        cfg.get("name"), cfg.get("task"), (", ".join(goal) if isinstance(goal, list) else goal) or "not set",
        ", ".join(cfg.get("sensors") or []),
        ", ".join(cfg.get("methods") or []) or "not set"))
    L.append("[recorded] stage %s; protocol %s; test set %s (.rs/state.yaml)" % (
        state.get("stage"), pmsg if locked else "not locked",
        ("opened for %s" % state.get("test_opened_run")) if state.get("test_opened") else "not opened"))
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    L.append("[recorded] runs: %d (%s) (experiments/*/run.json)" % (
        len(rows), ", ".join("%s %d" % kv for kv in sorted(counts.items())) or "none"))
    scored = [r for r in rows if r["value"] is not None and r["status"] == "done" and r["kind"] not in ("probe", "repeat")]
    if scored:
        b = sorted(scored, key=lambda r: r["value"], reverse=hib)[0]
        L.append("[recorded] best %s (validation): %s = %s%s, code %s (experiments/%s/metrics.json)" % (
            pm, b["name"], rslib.fmt(b["value"]), (" ± " + rslib.fmt(b["std"])) if b["std"] is not None else "",
            b["code"] or "—", b["name"]))
    fin = sorted([r for r in rows if r["finished"]], key=lambda r: r["finished"])
    if not a.brief:
        nmiss = sum(1 for l, _, _ in F.items if l == "missing")
        L.append("[recorded] readiness for '%s': %s (rs_check.py %s)" % (
            nxt_step, "READY" if not nmiss else "BLOCKED, %d missing" % nmiss, nxt_step))
        for r in fin[-3:][::-1]:
            L.append("[recorded] finished %s: %s; %s %s; Δ %s (%s) (experiments/%s/)" % (
                r["finished"][:16], r["name"], pm, rslib.fmt(r["value"]) or "—",
                ("%+.4g" % r["delta"]) if r["delta"] is not None else "—", r["verdict"], r["name"]))
        for r in rows:
            if r["status"] == "running":
                info = rslib.read_json(rslib.experiments_dir(root) / r["name"] / "run.json", {}) or {}
                L.append("[recorded] running: %s since %s" % (r["name"], info.get("started")))
        if entries:
            e = entries[-1]
            L.append("[recorded] last journal entry %s %s %s: %s (journal/%s)" % (
                e["date"], e["time"], e["kind"], e["text"].splitlines()[0][:120] if e["text"] else "", e["file"]))
    if open_q:
        L.append("[recorded] open questions: %s (journal/INDEX.md)" % "; ".join(
            "%s %s" % (e["id"], e["text"].splitlines()[0][:80]) for e in open_q[:(2 if a.brief else 5)]))
    steps = next_steps(root, cfg, state, rows, meta, open_q, F, nxt_step)
    for s in (steps[:2] if a.brief else steps):
        L.append("[inferred] next: %s" % s)
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    rslib.cli(main)
