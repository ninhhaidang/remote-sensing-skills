#!/usr/bin/env python3
"""Answer questions about runs, parameters, plan codes and the journal. Read-only.

Usage:
  rs_query.py runs [--status S] [--code C] [--kind K] [--param P] [--sort METRIC] [--top N]
  rs_query.py run NNN              everything about one run: config change, metrics, parent, children, journal
  rs_query.py lineage NNN          chain from the root run to NNN, then NNN's descendants
  rs_query.py param KEY            every run that changed KEY, with effect
  rs_query.py code CODE            every run for a plan code (H1, B1, A1)
  rs_query.py compare NNN MMM      all metrics side by side + config differences
  rs_query.py journal [--grep T] [--kind K] [--ref R]

Output is Markdown and ends with the files it was read from.
"""
import argparse
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    for _s in ("rs-setup", "rs-track"):
        sys.path.insert(0, str(_here.parents[1] / _s / "scripts"))
import rslib  # noqa: E402
import rs_ledger  # noqa: E402


def _f(v, signed=False):
    if v is None or v == "":
        return "—"
    return ("%+.4g" % v) if signed else rslib.fmt(v)


def table(rows, pm, extra_metrics=()):
    hdr = ["run", "parent", "kind", "code", "status", "change", pm or "primary", "±", "Δ", "verdict"] + list(extra_metrics)
    out = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    for r in rows:
        cells = [r["name"], r["parent"] or "—", r["kind"], r["code"] or "—", r["status"],
                 (r["change"] or "—").replace("|", "\\|"), _f(r["value"]), _f(r["std"]),
                 _f(r["delta"], True), r["verdict"]] + [_f(r.get("m_" + m)) for m in extra_metrics]
        out.append("| " + " | ".join(str(c) for c in cells) + " |")
    return "\n".join(out)


def flatten(d, prefix=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flatten(v, "%s%s." % (prefix, k)))
    else:
        out[prefix[:-1]] = d
    return out


def cmd_runs(root, a, rows, meta):
    sel = rows
    if a.status:
        sel = [r for r in sel if r["status"] == a.status]
    if a.code:
        sel = [r for r in sel if r["code"] == a.code]
    if a.kind:
        sel = [r for r in sel if r["kind"] == a.kind]
    if a.param:
        sel = [r for r in sel if a.param in r["param"].split("; ")]
    if a.sort:
        key = a.sort if a.sort in ("value", "delta", "compute_h") else "m_" + a.sort
        hib = meta["higher_is_better"] if a.sort in ("value", meta["primary"]) else True
        sel = sorted([r for r in sel if r.get(key) is not None], key=lambda r: r[key], reverse=hib)
    if a.top:
        sel = sel[:a.top]
    extra = [m for m in meta["metrics"] if m != meta["primary"]][:4]
    print(table(sel, meta["primary"], extra) if sel else "_no matching runs_")
    print("\n%d run(s). source: experiments/*/run.json, experiments/*/metrics.json" % len(sel))


def cmd_run(root, a, rows, meta):
    d = rslib.resolve_run(root, a.run)
    rec = rslib.load_run(root, d)
    info = rec["run"]
    by_id = {r["id"]: r for r in rows}
    row = by_id[rec["id"]]
    print("## %s" % d.name)
    print("- kind %s; code %s; status %s" % (info.get("kind"), info.get("code") or "—", rec["status"]))
    print("- parent: %s" % (by_id[info["parent"]]["name"] if info.get("parent") in by_id else "— (root)"))
    print("- change: %s" % (row["change"] or "—"))
    print("- why: %s" % (info.get("why") or "—"))
    print("- created %s; started %s; finished %s; compute %s h" % (
        info.get("created"), info.get("started") or "—", info.get("finished") or "—", _f(info.get("compute_hours"))))
    if info.get("note"):
        print("- note: %s" % info["note"])
    git = info.get("git") or {}
    if git.get("commit"):
        print("- git %s%s" % (git["commit"][:10], " (dirty)" if git.get("dirty") else ""))
    if rec["val"]:
        parent = rslib.load_run(root, rslib.resolve_run(root, info["parent"])) if info.get("parent") in by_id else None
        rep = meta["repeat_noise"]
        print("\n| metric (%s) | value | ± | n | parent | Δ | noise | verdict |" % rec["split"])
        print("|---|---|---|---|---|---|---|---|")
        for m, v in rec["val"].items():
            c = rs_ledger.compare(parent, rec, m, meta, rep) if parent and parent["status"] == "done" else {}
            print("| %s | %s | %s | %d | %s | %s | %s | %s |" % (
                m, _f(v["mean"]), _f(v["std"]), v["n"],
                _f(parent["val"].get(m, {}).get("mean")) if parent else "—",
                _f(c.get("delta"), True), _f(c.get("noise")) + (" (%s)" % c["noise_source"] if c.get("noise_source") else ""),
                c.get("verdict", "—")))
    if rec["test"]:
        print("\ntest: " + ", ".join("%s %s" % (k, _f(v["mean"])) for k, v in rec["test"].items()))
    kids = [r for r in rows if r["parent"] == rec["id"]]
    if kids:
        print("\nchildren:")
        for r in kids:
            print("- %s: %s → %s %s (%s)" % (r["name"], r["change"] or r["kind"], meta["primary"],
                                            _f(r["value"]), r["verdict"]))
    js = [e for e in rslib.parse_journal(root) if rec["id"] in e["refs"]]
    if js:
        print("\njournal:")
        for e in js:
            print("- %s %s %s%s: %s" % (e["date"], e["time"], e["kind"], (" " + e["id"]) if e["id"] else "",
                                        e["text"].splitlines()[0][:200]))
    print("\nsource: %s/run.json, %s/metrics.json, journal/*.md" % (d.relative_to(root), d.relative_to(root)))


def cmd_lineage(root, a, rows, meta):
    by_id = {r["id"]: r for r in rows}
    rid = "%03d" % rslib.run_num(a.run)
    if rid not in by_id:
        raise rslib.RSError("run %s not found" % rid)
    chain, cur = [], by_id[rid]
    while cur:
        chain.append(cur)
        cur = by_id.get(cur["parent"]) if cur["parent"] else None
    chain.reverse()
    print("## Lineage of %s (root first)\n" % by_id[rid]["name"])
    print(table(chain, meta["primary"]))
    desc, frontier = [], [rid]
    while frontier:
        nxt = [r for r in rows if r["parent"] in frontier]
        desc += nxt
        frontier = [r["id"] for r in nxt]
    if desc:
        print("\n## Descendants\n")
        print(table(desc, meta["primary"]))
    print("\nsource: experiments/*/run.json, experiments/*/metrics.json")


def cmd_param(root, a, rows, meta):
    sel = [r for r in rows if a.key in r["param"].split("; ")]
    print("## Runs that changed %s\n" % a.key)
    print(table(sel, meta["primary"]) if sel else "_none_")
    single = [r for r in sel if r["n_changes"] == 1 and r["delta"] is not None]
    if single:
        counts = {}
        for r in single:
            counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
        print("\nsingle-change comparisons: " + ", ".join("%s %d" % kv for kv in sorted(counts.items())))
    print("\nsource: experiments/*/run.json, experiments/*/metrics.json")


def cmd_code(root, a, rows, meta):
    sel = [r for r in rows if r["code"] == a.code]
    print("## Runs for %s\n" % a.code)
    print(table(sel, meta["primary"]) if sel else "_no runs for this code yet_")
    if a.code not in rslib.protocol_codes(root):
        print("\nnote: %s does not appear in docs/protocol.md" % a.code)
    print("\nsource: experiments/*/run.json, docs/protocol.md")


def cmd_compare(root, a, rows, meta):
    ra = rslib.load_run(root, rslib.resolve_run(root, a.a))
    rb = rslib.load_run(root, rslib.resolve_run(root, a.b))
    rep = meta["repeat_noise"]
    print("## %s vs %s (Δ = second − first)\n" % (ra["name"], rb["name"]))
    print("| metric | %s | %s | Δ | noise | verdict |" % (ra["id"], rb["id"]))
    print("|---|---|---|---|---|---|")
    for m in sorted(set(ra["val"]) | set(rb["val"])):
        c = rs_ledger.compare(ra, rb, m, meta, rep)
        print("| %s | %s | %s | %s | %s | %s |" % (
            m, _f(ra["val"].get(m, {}).get("mean")), _f(rb["val"].get(m, {}).get("mean")),
            _f(c["delta"], True), _f(c["noise"]) + (" (%s)" % c["noise_source"] if c["noise_source"] else ""),
            c["verdict"]))
    ca = flatten(rslib.load_yaml(ra["dir"] / "config.yaml")) if (ra["dir"] / "config.yaml").exists() else {}
    cb = flatten(rslib.load_yaml(rb["dir"] / "config.yaml")) if (rb["dir"] / "config.yaml").exists() else {}
    diffs = [(k, ca.get(k), cb.get(k)) for k in sorted(set(ca) | set(cb)) if ca.get(k) != cb.get(k)]
    print("\nconfig differences (%d):" % len(diffs))
    for k, x, y in diffs:
        print("- %s: %s → %s" % (k, rslib.fmt(x), rslib.fmt(y)))
    if len(diffs) > 1:
        print("\nnote: more than one parameter differs, so the Δ cannot be attributed to a single change.")
    print("\nsource: %s/, %s/" % (ra["dir"].relative_to(root), rb["dir"].relative_to(root)))


def cmd_journal(root, a, rows, meta):
    es = rslib.parse_journal(root)
    if a.kind:
        es = [e for e in es if e["kind"] == a.kind]
    if a.ref:
        es = [e for e in es if a.ref in e["refs"] or e["id"] == a.ref]
    if a.grep:
        es = [e for e in es if a.grep.lower() in e["text"].lower()]
    for e in es:
        print("- %s %s %s%s%s: %s (journal/%s)" % (
            e["date"], e["time"], e["kind"], (" " + e["id"]) if e["id"] else "",
            (" · ref " + ", ".join(e["refs"])) if e["refs"] else "", e["text"].replace("\n", " ")[:300], e["file"]))
    if not es:
        print("_no matching journal entries_")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("runs")
    s.add_argument("--status", choices=rslib.RUN_STATUSES)
    s.add_argument("--code")
    s.add_argument("--kind", choices=rslib.RUN_KINDS)
    s.add_argument("--param")
    s.add_argument("--sort")
    s.add_argument("--top", type=int)
    s = sub.add_parser("run")
    s.add_argument("run")
    s = sub.add_parser("lineage")
    s.add_argument("run")
    s = sub.add_parser("param")
    s.add_argument("key")
    s = sub.add_parser("code")
    s.add_argument("code")
    s = sub.add_parser("compare")
    s.add_argument("a")
    s.add_argument("b")
    s = sub.add_parser("journal")
    s.add_argument("--grep")
    s.add_argument("--kind", choices=rslib.JOURNAL_KINDS)
    s.add_argument("--ref")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    rows, meta = rs_ledger.build(root, quiet=True, write=False)
    {"runs": cmd_runs, "run": cmd_run, "lineage": cmd_lineage, "param": cmd_param, "code": cmd_code,
     "compare": cmd_compare, "journal": cmd_journal}[a.cmd](root, a, rows, meta)
    return 0


if __name__ == "__main__":
    rslib.cli(main)
