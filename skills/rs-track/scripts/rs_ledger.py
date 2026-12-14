#!/usr/bin/env python3
"""Rebuild the experiment ledger and report from the run directories.

Usage:
  python .rs/bin/rs_ledger.py build      # experiments/ledger.csv
  python .rs/bin/rs_ledger.py report     # ledger.csv + REPORT.md + figures/

Both also write experiments/NNN-name/README.md: what the run changed, why, and
its result in plain words, for someone browsing the folder.

The run directories are the source of truth; ledger.csv, REPORT.md, the run
READMEs and experiments/figures/ are derived and can be rebuilt at any time.

Comparison rule: each run is compared with its parent on the primary metric.
The noise floor is 2 × the standard deviation of the difference between two
runs that differ only by chance. It comes from, in order:
  1. track.noise.<metric> in .rs/config.yaml                    (source "config")
  2. 2 × sqrt(2) × pooled std of repeat groups (parent + repeats) (source "repeats")
  3. 2 × sqrt(sa²/na + sb²/nb) from the seed stds of the two runs (source "seeds")
Verdicts: better | worse | within-noise | no-noise-estimate | no-parent | n/a.
"""
import argparse
import csv
import math
import re
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    sys.path.insert(0, str(_here.parents[1] / "rs-setup" / "scripts"))
import rslib  # noqa: E402

BASE_COLS = ["id", "name", "parent", "kind", "code", "sweep", "change", "param", "old", "new",
             "n_changes", "status", "split", "primary", "value", "std", "n_seeds", "delta",
             "noise", "noise_source", "verdict", "compute_h", "created", "finished", "why"]


VERDICT_WORDS = {
    "better": "better than its parent, beyond the noise",
    "worse": "worse than its parent, beyond the noise",
    "within-noise": "no measurable effect",
    "no-noise-estimate": "can't tell yet (no noise estimate)",
    "no-parent": "starting point",
    "n/a": "not compared",
}
LEGEND = ("Verdict words: *better* / *worse* = the difference is larger than the noise floor; "
          "*within-noise* = no measurable effect, even if the number moved; *no-noise-estimate* = "
          "can't tell yet, repeats of the baseline are needed. Probes are exploration and never "
          "count as evidence.")


def _meta(root):
    cfg = rslib.load_config(root)
    pm = rslib.get_dotted(cfg, "track.primary_metric")
    hib = rslib.get_dotted(cfg, "track.higher_is_better", True)
    noise_cfg = rslib.get_dotted(cfg, "track.noise", {}) or {}
    return {"primary": pm, "higher_is_better": bool(hib),
            "noise_cfg": {k: float(v) for k, v in noise_cfg.items() if rslib.is_num(v)},
            "summary_every": int(rslib.get_dotted(cfg, "track.summary_every", 5) or 5)}


def repeat_noise(runs):
    """Per metric: (noise floor, number of repeat runs behind it). The floor is 2 × the std
    of a difference of two runs = 2 × sqrt(2) × pooled std over groups {parent + its repeats}."""
    by_id = {r["id"]: r for r in runs}
    groups = {}
    for r in runs:
        info = r["run"]
        if info.get("kind") == "repeat" and r["status"] == "done" and info.get("parent") in by_id:
            groups.setdefault(info["parent"], [by_id[info["parent"]]]).append(r)
    out, count = {}, {}
    metrics = set()
    for g in groups.values():
        for r in g:
            metrics.update(r["val"].keys())
    for m in metrics:
        num = den = 0.0
        for g in groups.values():
            vals = [r["val"][m]["mean"] for r in g if r["status"] == "done" and m in r["val"]]
            if len(vals) >= 2:
                mu = sum(vals) / len(vals)
                num += sum((v - mu) ** 2 for v in vals)
                den += len(vals) - 1
        if den > 0:
            out[m] = 2 * math.sqrt(2 * num / den)
            count[m] = int(den)
    return out, count


def noise_for(metric, a, b, meta, rep):
    if metric in meta["noise_cfg"]:
        return meta["noise_cfg"][metric], "config"
    if metric in rep:
        return rep[metric], "repeats"
    sa = a["val"].get(metric, {}).get("std") if a else None
    sb = b["val"].get(metric, {}).get("std") if b else None
    if sa is not None and sb is not None:
        return 2 * math.sqrt(sa ** 2 / a["val"][metric]["n"] + sb ** 2 / b["val"][metric]["n"]), "seeds"
    return None, None


def verdict(delta, noise, hib):
    if delta is None:
        return "n/a"
    if noise is None:
        return "no-noise-estimate"
    if abs(delta) <= noise:
        return "within-noise"
    return "better" if (delta > 0) == hib else "worse"


def compare(a, b, metric, meta, rep):
    """Compare run b against run a on one metric. Returns dict."""
    if not a or metric not in a["val"] or metric not in b["val"]:
        return {"delta": None, "noise": None, "noise_source": None, "verdict": "n/a"}
    delta = b["val"][metric]["mean"] - a["val"][metric]["mean"]
    noise, src = noise_for(metric, a, b, meta, rep)
    return {"delta": delta, "noise": noise, "noise_source": src,
            "verdict": verdict(delta, noise, meta["higher_is_better"])}


def build(root, quiet=False, write=True):
    meta = _meta(root)
    runs = rslib.load_runs(root)
    by_id = {r["id"]: r for r in runs}
    rep, meta["repeat_count"] = repeat_noise(runs)
    meta["repeat_noise"] = rep
    pm = meta["primary"]
    metric_names = []
    for r in runs:
        for k in r["val"]:
            if k not in metric_names:
                metric_names.append(k)
    rows = []
    for r in runs:
        info = r["run"]
        ch = info.get("changes") or []
        parent = by_id.get(info.get("parent")) if info.get("parent") else None
        row = {
            "id": r["id"], "name": r["name"], "parent": info.get("parent"),
            "kind": info.get("kind", "?"), "code": info.get("code"), "sweep": info.get("sweep"),
            "change": rslib.change_label(info),
            "param": "; ".join(c["param"] for c in ch),
            "old": rslib.fmt_val(ch[0]["old"]) if len(ch) == 1 else "",
            "new": rslib.fmt_val(ch[0]["new"]) if len(ch) == 1 else "",
            "n_changes": len(ch), "status": r["status"], "split": r["split"], "primary": pm,
            "value": None, "std": None, "n_seeds": None, "delta": None, "noise": None,
            "noise_source": None, "verdict": "n/a", "compute_h": info.get("compute_hours"),
            "created": info.get("created"), "finished": info.get("finished"),
            "why": info.get("why"),
        }
        if pm and pm in r["val"]:
            v = r["val"][pm]
            row.update(value=v["mean"], std=v["std"], n_seeds=v["n"])
            if not info.get("parent"):
                row["verdict"] = "no-parent"
            elif parent is not None and r["status"] == "done" and parent["status"] == "done":
                row.update(compare(parent, r, pm, meta, rep))
        for m in metric_names:
            row["m_" + m] = r["val"][m]["mean"] if m in r["val"] else None
        if pm and r["test"].get(pm):
            row["test_" + pm] = r["test"][pm]["mean"]
        rows.append(row)
    if write:
        exp = rslib.experiments_dir(root)
        exp.mkdir(parents=True, exist_ok=True)
        cols = BASE_COLS + ["m_" + m for m in metric_names]
        if pm and any(("test_" + pm) in row for row in rows):
            cols.append("test_" + pm)
        with open(exp / "ledger.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for row in rows:
                w.writerow({k: _csv(row.get(k)) for k in cols})
        by_id = {row["id"]: row for row in rows}
        for row in rows:
            run_dir = exp / row["name"]
            if run_dir.is_dir():
                (run_dir / "README.md").write_text(run_readme(row, by_id.get(row["parent"]), pm),
                                                   encoding="utf-8")
        if not quiet:
            print("experiments/ledger.csv: %d run(s)" % len(rows))
    meta["metrics"] = metric_names
    meta["runs"] = runs
    return rows, meta


def run_readme(row, parent, pm):
    """A plain-language page for one run folder."""
    L = ["# Run %s" % row["name"], "",
         "<!-- Generated by .rs/bin/rs_ledger.py from run.json and metrics.json. Do not edit. -->", ""]
    if row["kind"] == "repeat":
        what = "the same settings as %s, run again to measure noise" % row["parent"]
    elif row["change"]:
        what = "%s, starting from run %s" % (row["change"], parent["name"] if parent else row["parent"]) \
            if row["parent"] else row["change"]
    else:
        what = "starting configuration" + (" (from run %s)" % row["parent"] if row["parent"] else "")
    L.append("- **What changed:** %s." % what)
    if row["why"]:
        L.append("- **Why:** %s" % row["why"].rstrip(".") + ".")
    if row["kind"] == "probe":
        L.append("- **Counts as:** exploration (probe). Recorded, but never evidence in the paper.")
    elif row["kind"] == "process":
        L.append("- **Counts as:** processing: it produces data or a product, not metrics%s." % (
            " (plan item %s)" % row["code"] if row["code"] else ""))
    elif row["code"]:
        L.append("- **Counts as:** plan item %s (%s run)." % (row["code"], row["kind"]))
    L.append("- **Status:** %s%s." % (row["status"], (", finished %s" % row["finished"]) if row["finished"] else ""))
    if row["value"] is not None:
        res = "%s %s" % (pm, _f(row["value"]))
        if row["std"] is not None:
            res += " ± %s over %s seeds" % (_f(row["std"]), row["n_seeds"])
        res += " on validation"
        if row["delta"] is not None:
            res += "; %s vs run %s: **%s** [%s]" % (_f(row["delta"], True), row["parent"],
                                                   VERDICT_WORDS.get(row["verdict"], row["verdict"]),
                                                   row["verdict"])
        L.append("- **Result:** %s." % res)
    if pm and row.get("test_" + pm) is not None:
        L.append("- **Test set:** %s %s (the project's single test evaluation)." % (pm, _f(row["test_" + pm])))
    L += ["", "Files: `config.yaml` (all settings), `run.json` (lineage and status), "
          "`metrics.json` (numbers from the evaluate script), `log.txt` (output).", ""]
    return "\n".join(L)


def in_short(rows, meta, state):
    """Plain-language summary for the top of REPORT.md."""
    pm, hib = meta["primary"], meta["higher_is_better"]
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    failed = sum(1 for r in rows if r["status"] in ("failed", "aborted"))
    L = ["## In short", "",
         "- %d run(s): %d planned, %d probe(s), %d repeat(s)%s%s." % (
             len(rows), len(rows) - kinds.get("probe", 0) - kinds.get("repeat", 0) - kinds.get("process", 0),
             kinds.get("probe", 0), kinds.get("repeat", 0),
             (", %d processing" % kinds["process"]) if kinds.get("process") else "",
             ("; %d failed" % failed) if failed else "")]
    coded = [r for r in rows if r["kind"] not in ("probe", "repeat") and r["status"] == "done"
             and r["value"] is not None]
    if coded:
        b = sorted(coded, key=lambda r: r["value"], reverse=hib)[0]
        L.append("- Best so far: run %s, %s %s%s (validation)." % (
            b["name"], pm, _f(b["value"]), (" ± " + _f(b["std"])) if b["std"] is not None else ""))
    for verdict, label in (("better", "Helped, beyond the noise"), ("worse", "Hurt, beyond the noise"),
                           ("within-noise", "No measurable effect")):
        hits = [r for r in coded if r["verdict"] == verdict and r["change"]]
        if hits:
            L.append("- %s: %s." % (label, "; ".join("%s (run %s)" % (r["change"], r["id"]) for r in hits[:6])
                                    + ("; and %d more" % (len(hits) - 6) if len(hits) > 6 else "")))
    unknown = sum(1 for r in coded if r["verdict"] == "no-noise-estimate")
    if unknown:
        L.append("- Can't tell yet for %d run(s): no noise estimate; repeats of the baseline are needed." % unknown)
    if state.get("test_opened"):
        L.append("- Test set: opened once, for run %s." % state.get("test_opened_run"))
    else:
        L.append("- Test set: not opened. Every number here is a validation number.")
    L += ["", LEGEND, ""]
    return L


def _csv(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return repr(round(v, 10))
    return v


def summary_due(root, rows=None):
    """Number of finished runs since the last summary if a summary is due, else 0."""
    meta = _meta(root)
    if rows is None:
        rows, _ = build(root, quiet=True, write=False)
    last = int(rslib.load_state(root).get("last_summary_count") or 0)
    since = finished_count(rows) - last
    return since if since >= meta["summary_every"] else 0


def finished_count(rows):
    return sum(1 for r in rows if r["status"] in ("done", "failed", "aborted"))


# -------------------------------------------------------------------- report

def _f(v, signed=False):
    if v is None or v == "":
        return ""
    return ("%+.4g" % v) if signed else rslib.fmt(v)


def _safe(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", name)


def _figures(root, rows, meta, by_param):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return {}, "matplotlib not installed; figures skipped"
    figdir = rslib.experiments_dir(root) / "figures"
    figdir.mkdir(parents=True, exist_ok=True)
    pm = meta["primary"]
    out = {}
    by_id = {r["id"]: r for r in rows}
    # overview: primary metric by run
    pts = [r for r in rows if r["value"] is not None and r["kind"] not in ("probe", "repeat")]
    if pts:
        fig, ax = plt.subplots(figsize=(max(5, 0.45 * len(pts) + 2), 3.2))
        xs = list(range(len(pts)))
        ax.errorbar(xs, [r["value"] for r in pts], yerr=[r["std"] or 0 for r in pts], fmt="o",
                    color="#3b6ea5", ecolor="#9fb7d1", capsize=2)
        ax.set_xticks(xs)
        ax.set_xticklabels([r["id"] for r in pts], rotation=90, fontsize=7)
        ax.set_ylabel(pm)
        ax.set_title("%s by run (validation)" % pm, fontsize=10)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(figdir / "runs.png", dpi=130)
        plt.close(fig)
        out["__runs__"] = "figures/runs.png"
    for param, prs in by_param.items():
        series = {}
        for r in prs:
            p = by_id.get(r["parent"])
            if r["value"] is None:
                continue
            s = series.setdefault(r["parent"], [])
            if p and p["value"] is not None and not any(x[2] == p["id"] for x in s):
                s.append((r["old"], p["value"], p["id"], p["std"]))
            s.append((r["new"], r["value"], r["id"], r["std"]))
        if not series:
            continue
        allx = [x for s in series.values() for x, _, _, _ in s]
        numeric = all(isinstance(rslib.parse_scalar(x), (int, float)) and not isinstance(
            rslib.parse_scalar(x), bool) for x in allx)
        cats = sorted(set(allx), key=lambda x: (rslib.parse_scalar(x) if numeric else x))
        fig, ax = plt.subplots(figsize=(5, 3.2))
        for parent_id, s in series.items():
            if numeric:
                s = sorted(s, key=lambda t: rslib.parse_scalar(t[0]))
                xs = [rslib.parse_scalar(t[0]) for t in s]
            else:
                xs = [cats.index(t[0]) for t in s]
            ax.errorbar(xs, [t[1] for t in s], yerr=[t[3] or 0 for t in s], marker="o",
                        capsize=2, label="parent %s" % parent_id)
            for x, t in zip(xs, s):
                ax.annotate(t[2], (x, t[1]), fontsize=6, xytext=(2, 3), textcoords="offset points")
        if numeric:
            vals = [rslib.parse_scalar(x) for x in allx]
            if min(vals) > 0 and max(vals) / min(vals) >= 100:
                ax.set_xscale("log")
        else:
            ax.set_xticks(range(len(cats)))
            ax.set_xticklabels(cats, rotation=30, fontsize=7)
        ax.set_xlabel(param)
        ax.set_ylabel(pm)
        ax.grid(alpha=0.3)
        if len(series) > 1:
            ax.legend(fontsize=7)
        fig.tight_layout()
        name = "param_%s.png" % _safe(param)
        fig.savefig(figdir / name, dpi=130)
        plt.close(fig)
        out[param] = "figures/" + name
    return out, None


def report(root):
    rows, meta = build(root, quiet=True)
    state = rslib.load_state(root)
    pm = meta["primary"]
    hib = meta["higher_is_better"]
    L = ["# Experiment report", "",
         "<!-- Generated by .rs/bin/rs_ledger.py report from experiments/*/. Do not edit. -->", ""]
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    L.append("Generated %s · primary metric **%s** (%s is better) · %d run(s): %s" % (
        rslib.now_iso(), pm or "not set", "higher" if hib else "lower", len(rows),
        ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items())) or "none"))
    L.append("")
    if meta["noise_cfg"].get(pm) is not None:
        L.append("Noise floor for %s: %s (config)." % (pm, _f(meta["noise_cfg"][pm])))
    elif pm in meta["repeat_noise"]:
        n = meta["repeat_count"][pm]
        L.append("Noise floor for %s: %s (2 × std of a difference between two runs, from %d repeat "
                 "run(s))%s." % (pm, _f(meta["repeat_noise"][pm]), n,
                                "" if n >= 3 else "; fewer than 3 repeats, so the floor itself is rough"))
    else:
        L.append("Noise floor for %s: not configured and no repeat runs; estimated per comparison from "
                 "seeds when available, otherwise verdict is `no-noise-estimate`." % pm)
    L.append("")
    if not pm:
        L.append("_track.primary_metric is not set in .rs/config.yaml; nothing to compare._")
        _write_report(root, L)
        return rows, meta

    L += in_short(rows, meta, state)
    scored = [r for r in rows if r["value"] is not None and r["status"] == "done" and r["kind"] not in ("probe", "repeat")]
    best = sorted(scored, key=lambda r: r["value"], reverse=hib)[:5]
    L += ["## Best runs (validation; probes and repeats excluded)", ""]
    if best:
        L += ["| rank | run | code | %s | ± | Δ vs parent | verdict |" % pm, "|---|---|---|---|---|---|---|"]
        for i, r in enumerate(best, 1):
            L.append("| %d | %s | %s | %s | %s | %s | %s |" % (
                i, r["name"], r["code"] or "", _f(r["value"]), _f(r["std"]), _f(r["delta"], True), r["verdict"]))
    else:
        L.append("_no finished runs yet_")
    L.append("")

    codes = rslib.protocol_codes(root)
    if codes:
        L += ["## Plan coverage", "", "| code | runs | done | best run | best %s |" % pm, "|---|---|---|---|---|"]
        for c in codes:
            rc = [r for r in rows if r["code"] == c]
            dc = [r for r in rc if r["status"] == "done" and r["value"] is not None
                  and r["kind"] not in ("probe", "repeat")]
            b = sorted(dc, key=lambda r: r["value"], reverse=hib)[0] if dc else None
            L.append("| %s | %d | %d | %s | %s |" % (c, len(rc), len(dc), b["name"] if b else "—",
                                                     _f(b["value"]) if b else "—"))
        L.append("")

    by_param = {}
    for r in rows:
        if r["n_changes"] == 1 and r["kind"] in ("single", "sweep"):
            by_param.setdefault(r["param"], []).append(r)
    figs, fig_note = _figures(root, rows, meta, by_param)

    L += ["## All runs", ""]
    if "__runs__" in figs:
        L += ["![%s by run](%s)" % (pm, figs["__runs__"]), ""]
    L += ["| run | parent | kind | code | change | status | %s | ± | Δ | noise | verdict | h |" % pm,
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["name"], r["parent"] or "", r["kind"], r["code"] or "", r["change"].replace("|", "\\|"),
            r["status"], _f(r["value"]), _f(r["std"]), _f(r["delta"], True),
            (_f(r["noise"]) + (" (%s)" % r["noise_source"] if r["noise_source"] else "")) if r["noise"] else "",
            r["verdict"], _f(r["compute_h"])))
    L.append("")

    by_id = {r["id"]: r for r in rows}
    if by_param:
        L += ["## By parameter", ""]
        for param, prs in by_param.items():
            L += ["### %s" % param, "", "| run | parent | old → new | parent %s | %s | Δ | verdict |" % (pm, pm),
                  "|---|---|---|---|---|---|---|"]
            for r in prs:
                p = by_id.get(r["parent"])
                L.append("| %s | %s | %s → %s | %s | %s | %s | %s |" % (
                    r["name"], r["parent"], r["old"], r["new"], _f(p["value"]) if p else "",
                    _f(r["value"]), _f(r["delta"], True), r["verdict"]))
            L.append("")
            if param in figs:
                L += ["![%s](%s)" % (param, figs[param]), ""]
    if fig_note:
        L += ["_%s_" % fig_note, ""]

    L += ["## Lineage", "", "```"]
    children = {}
    for r in rows:
        children.setdefault(r["parent"], []).append(r)

    def walk(pid, prefix):
        kids = children.get(pid, [])
        for i, r in enumerate(kids):
            last = i == len(kids) - 1
            tag = "%s [%s%s] %s %s" % (r["name"], r["kind"], (" " + r["code"]) if r["code"] else "",
                                      _f(r["value"]) or r["status"],
                                      ("%s %s" % (_f(r["delta"], True), r["verdict"])) if r["delta"] is not None else "")
            L.append(prefix + ("└── " if last else "├── ") + tag.rstrip())
            walk(r["id"], prefix + ("    " if last else "│   "))
    roots = [r for r in rows if not r["parent"] or r["parent"] not in by_id]
    for r in roots:
        L.append("%s [%s%s] %s" % (r["name"], r["kind"], (" " + r["code"]) if r["code"] else "",
                                   _f(r["value"]) or r["status"]))
        walk(r["id"], "")
    L += ["```", ""]

    L += ["## Test set", ""]
    if state.get("test_opened"):
        tr = next((r for r in rows if r["name"] == state.get("test_opened_run")), None)
        tv = tr.get("test_" + pm) if tr else None
        L.append("Opened %s for run %s, approved by %s. Test %s: %s." % (
            state.get("test_opened_at"), state.get("test_opened_run"), state.get("test_approved_by"),
            pm, _f(tv) if tv is not None else "not evaluated yet"))
    else:
        L.append("Not opened. All numbers above are validation numbers.")
    L.append("")

    problems = [r for r in rows if r["status"] in ("failed", "aborted")]
    if problems:
        L += ["## Failed or aborted runs", ""]
        for r in problems:
            info = rslib.read_json(rslib.experiments_dir(root) / r["name"] / "run.json", {}) or {}
            L.append("- %s (%s): %s" % (r["name"], r["status"], info.get("note") or "no note"))
        L.append("")
    _write_report(root, L)
    return rows, meta


def _write_report(root, L):
    p = rslib.experiments_dir(root) / "REPORT.md"
    p.write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", default="build", choices=["build", "report"])
    ap.add_argument("--root")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    if a.cmd == "build":
        build(root, quiet=a.quiet)
    else:
        rows, _ = report(root)
        if not a.quiet:
            print("experiments/ledger.csv, experiments/REPORT.md: %d run(s)" % len(rows))
    return 0


if __name__ == "__main__":
    rslib.cli(main)
