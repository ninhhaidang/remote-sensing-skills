#!/usr/bin/env python3
"""Append-only research journal: journal/YYYY-MM-DD.md + generated INDEX.md.

Usage:
  rs_journal.py add --kind note|question|answer|decision|deadend|lesson --text "..." [--ref 007,Q2]
  rs_journal.py add --kind note --text -          (read the text from stdin)
  rs_journal.py show [--last N] [--kind K] [--ref R] [--grep TEXT] [--since YYYY-MM-DD]
  rs_journal.py due                               (is a periodic summary due?)
  rs_journal.py facts                             (script facts for the next summary)
  rs_journal.py summary --text "..."              (record the summary; resets the counter)
  rs_journal.py index                             (rebuild journal/INDEX.md)

Kinds with ids: question Q#, decision D#, deadend X#, lesson L#, summary S#.
An 'answer' must reference the question it closes (--ref Q2).
Kinds 'run', 'protocol' and 'test' are written by the other scripts.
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

USER_KINDS = ["note", "question", "answer", "decision", "deadend", "lesson"]


def cmd_add(root, a):
    text = sys.stdin.read() if a.text == "-" else a.text
    refs = [r.strip() for r in (a.ref or "").split(",") if r.strip()]
    if a.kind == "answer":
        qs = [r for r in refs if r.startswith("Q")]
        if not qs:
            raise rslib.RSError("an answer needs --ref Q<n> (the question it closes)")
        known = {e["id"] for e in rslib.parse_journal(root) if e["kind"] == "question"}
        for q in qs:
            if q not in known:
                raise rslib.RSError("question %s not found in the journal" % q)
    eid = rslib.append_journal(root, a.kind, text, refs)
    print("journal/%s.md: %s%s" % (rslib.today(), a.kind, (" " + eid) if eid else ""))
    return 0


def cmd_show(root, a):
    es = rslib.parse_journal(root)
    if a.kind:
        es = [e for e in es if e["kind"] == a.kind]
    if a.ref:
        es = [e for e in es if a.ref in e["refs"] or e.get("id") == a.ref
              or any(rslib.run_num(r) == rslib.run_num(a.ref) for r in e["refs"]
                     if r[:1].isdigit() and a.ref[:1].isdigit())]
    if a.grep:
        g = a.grep.lower()
        es = [e for e in es if g in e["text"].lower()]
    if a.since:
        es = [e for e in es if e["date"] >= a.since]
    if a.last:
        es = es[-a.last:]
    for e in es:
        head = "%s %s · %s%s%s" % (e["date"], e["time"], e["kind"], (" " + e["id"]) if e["id"] else "",
                                   (" · ref " + ", ".join(e["refs"])) if e["refs"] else "")
        print("## " + head)
        print(e["text"])
        print("(source: journal/%s)\n" % e["file"])
    if not es:
        print("no matching journal entries")
    return 0


def cmd_due(root, a):
    rows, meta = rs_ledger.build(root, quiet=True, write=False)
    last = int(rslib.load_state(root).get("last_summary_count") or 0)
    since = rs_ledger.finished_count(rows) - last
    every = meta["summary_every"]
    print("summary due: %s (%d run(s) finished since the last summary; threshold %d)" % (
        "yes" if since >= every else "no", since, every))
    return 0


def _since_last(root, rows):
    last = int(rslib.load_state(root).get("last_summary_count") or 0)
    fin = [r for r in rows if r["status"] in ("done", "failed", "aborted")]
    fin.sort(key=lambda r: (r["finished"] or "", r["id"]))
    return fin[last:], last


def cmd_facts(root, a):
    rows, meta = rs_ledger.build(root, quiet=True, write=False)
    new, last = _since_last(root, rows)
    pm = meta["primary"]
    hib = meta["higher_is_better"]
    print("# Facts for the next journal summary (from experiments/*/ and journal/)")
    print("primary metric: %s (%s is better)\n" % (pm, "higher" if hib else "lower"))
    print("## Runs finished since the last summary (%d)" % len(new))
    for r in new:
        print("- %s [%s%s] %s; change: %s; %s %s%s; Δ vs %s: %s (%s)%s" % (
            r["name"], r["kind"], (" " + r["code"]) if r["code"] else "", r["status"],
            r["change"] or "—", pm, rslib.fmt(r["value"]) or "—",
            (" ± " + rslib.fmt(r["std"])) if r["std"] is not None else "",
            r["parent"] or "—", ("%+.4g" % r["delta"]) if r["delta"] is not None else "—",
            r["verdict"], ("; why: " + r["why"]) if r["why"] else ""))
    scored = [r for r in rows if r["value"] is not None and r["status"] == "done" and r["kind"] not in ("probe", "repeat")]
    if scored:
        b = sorted(scored, key=lambda r: r["value"], reverse=hib)[0]
        print("\n## Best run so far\n- %s: %s %s" % (b["name"], pm, rslib.fmt(b["value"])))
    counts = {}
    for r in new:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    if counts:
        print("\n## Verdicts in this batch\n- " + ", ".join("%s: %d" % kv for kv in sorted(counts.items())))
    es = rslib.parse_journal(root)
    last_sum = max((i for i, e in enumerate(es) if e["kind"] == "summary"), default=-1)
    recent = [e for e in es[last_sum + 1:] if e["kind"] in ("decision", "deadend", "lesson", "question", "answer")]
    if recent:
        print("\n## Journal entries since the last summary")
        for e in recent:
            print("- %s %s %s: %s" % (e["date"], e["kind"], e["id"] or "", e["text"].splitlines()[0][:160]))
    opens = [l for l in (rslib.journal_dir(root) / "INDEX.md").read_text(encoding="utf-8").split("## ")
             if l.startswith("Open questions")] if (rslib.journal_dir(root) / "INDEX.md").exists() else []
    if opens:
        print("\n## " + opens[0].strip())
    print("\nsources: experiments/*/run.json, experiments/*/metrics.json, journal/*.md")
    return 0


def cmd_summary(root, a):
    text = sys.stdin.read() if a.text == "-" else a.text
    rows, _ = rs_ledger.build(root, quiet=True, write=False)
    new, last = _since_last(root, rows)
    eid = rslib.append_journal(root, "summary", text, refs=[r["id"] for r in new][:30])
    rslib.update_state(root, last_summary_count=rs_ledger.finished_count(rows))
    print("journal/%s.md: summary %s covering %d run(s)" % (rslib.today(), eid, len(new)))
    return 0


def cmd_index(root, a):
    es = rslib.rebuild_journal_index(root)
    print("journal/INDEX.md rebuilt from %d entries" % len(es))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--kind", required=True, choices=USER_KINDS)
    s.add_argument("--text", required=True)
    s.add_argument("--ref", help="comma-separated: run ids (007), journal ids (Q2, D1), 'protocol'")
    s = sub.add_parser("show")
    s.add_argument("--last", type=int)
    s.add_argument("--kind", choices=rslib.JOURNAL_KINDS)
    s.add_argument("--ref")
    s.add_argument("--grep")
    s.add_argument("--since")
    sub.add_parser("due")
    sub.add_parser("facts")
    s = sub.add_parser("summary")
    s.add_argument("--text", required=True)
    sub.add_parser("index")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    return {"add": cmd_add, "show": cmd_show, "due": cmd_due, "facts": cmd_facts,
            "summary": cmd_summary, "index": cmd_index}[a.cmd](root, a)


if __name__ == "__main__":
    rslib.cli(main)
