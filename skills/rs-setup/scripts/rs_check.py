#!/usr/bin/env python3
"""Check that the files a step needs exist and are valid.

Usage:
  python .rs/bin/rs_check.py <step> [--run NNN] [--json]

Steps (each includes the checks of the steps before it):
  setup   .rs/config.yaml and .rs/state.yaml are valid (name, sensors, task set)
  plan    + research notes (warning only)
  data    + the rest of the profile is set; docs/protocol.md exists, is locked
            and unchanged, has plan codes; track.primary_metric is set.
            (This is what coded runs need; rs-data itself may start before it.)
  exp     + data/manifest.json, docs/data-card.md, data/split.json when
            has_learning, official split when data_mode is public-benchmark
  test    + test set not opened yet; --run names a finished run
  write   + ledger and REPORT.md exist with a finished run; products and
            docs/accuracy.md when goal is application or data-product
  all     every check above that applies, plus integrity checks

Exit code 0 when nothing is missing (warnings allowed), 1 otherwise.
"""
import argparse
import json
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    sys.path.insert(0, str(_here.parents[1] / "rs-setup" / "scripts"))
import rslib  # noqa: E402

ORDER = ["setup", "plan", "data", "exp", "test", "write"]


class Findings:
    def __init__(self):
        self.items = []

    def ok(self, msg):
        self.items.append(("ok", msg, None))

    def missing(self, msg, fix):
        self.items.append(("missing", msg, fix))

    def warn(self, msg, fix=None):
        self.items.append(("warn", msg, fix))

    @property
    def blocked(self):
        return any(l == "missing" for l, _, _ in self.items)


def check_setup(root, F):
    cfg = state = None
    try:
        cfg = rslib.load_config(root)
    except rslib.RSError as e:
        F.missing(str(e), "set the project up (rs-setup)")
        return None, None
    except Exception as e:
        F.missing(".rs/config.yaml is not valid YAML: %s" % e, "fix the file")
        return None, None
    try:
        state = rslib.load_state(root)
    except Exception as e:
        F.missing(".rs/state.yaml unreadable: %s" % e, "re-run rs_init.py (keeps existing files)")
        return cfg, None
    bad = False
    for k in rslib.unset_keys(cfg, rslib.SETUP_CONFIG_KEYS):
        F.missing("config: '%s' is not set" % k, "edit .rs/config.yaml")
        bad = True
    later = rslib.unset_keys(cfg, rslib.PLAN_CONFIG_KEYS)
    if later:
        F.warn("config: not set yet: %s" % ", ".join(later), "settle them while planning (rs-plan)")
    for k, allowed in rslib.ENUMS.items():  # other values are allowed; the skills just do not branch on them
        v = cfg.get(k)
        other = [x for x in (v if isinstance(v, list) else [v]) if x not in (None, "") and x not in allowed]
        if other:
            F.warn("config: %s %s is not one the skills branch on (%s)" % (
                k, ", ".join(map(str, other)), ", ".join(allowed)), "fine if intended")
    for k, known in (("sensors", rslib.KNOWN_SENSORS), ("methods", rslib.KNOWN_METHODS)):
        v = cfg.get(k)
        if v is not None and not isinstance(v, list):
            F.missing("config: '%s' must be a list" % k, "e.g. %s: [%s]" % (k, known[0]))
            bad = True
        for name in (v or []) if isinstance(v, list) else []:
            if name not in known:
                F.warn("config: %s '%s' has no knowledge pack (known: %s)" % (
                    k, name, ", ".join(known)), "add a pack or fix the name")
    if cfg.get("has_learning") is not None and not isinstance(cfg.get("has_learning"), bool):
        F.missing("config: has_learning must be true or false", "edit .rs/config.yaml")
        bad = True
    if not bad:
        F.ok("config valid (%s: %s, goal %s)" % (cfg.get("name"), cfg.get("task"), cfg.get("goal")))
    return cfg, state


def check_plan(root, cfg, state, F):
    rd = Path(root) / "docs" / "research"
    notes = [p for p in rd.glob("*.md")] if rd.exists() else []
    if notes:
        F.ok("research notes: %d file(s) in docs/research/" % len(notes))
    else:
        F.warn("no research notes in docs/research/", "research first (rs-research; optional but recommended)")


def check_data(root, cfg, state, F):
    for k in rslib.unset_keys(cfg, rslib.PLAN_CONFIG_KEYS):
        F.missing("config: '%s' is not set" % k, "set it in .rs/config.yaml while planning (rs-plan)")
    p = rslib.protocol_path(root)
    if not p.exists():
        F.missing("docs/protocol.md does not exist", "draft the plan (rs-plan)")
        return
    locked, ok, msg = rslib.protocol_status(root, state)
    if not locked:
        F.missing("protocol is not locked", "finish the plan, then ask the user to confirm the lock "
                  "(rs_state.py ask plan)")
    elif not ok:
        F.missing(msg, "ask the user to confirm an amendment (rs_state.py ask amend \"<reason>\")")
    else:
        F.ok("protocol %s" % msg)
    codes = rslib.protocol_codes(root)
    if not codes:
        F.missing("protocol has no plan codes (H1, B1, A1, ...)", "add coded items to the plan (rs-plan)")
    else:
        F.ok("protocol codes: %s" % ", ".join(codes))
    pm = rslib.get_dotted(cfg, "track.primary_metric")
    if not pm:
        F.missing("track.primary_metric is not set in .rs/config.yaml", "set it while planning (rs-plan)")
    else:
        F.ok("primary metric: %s (%s is better)" % (
            pm, "higher" if rslib.get_dotted(cfg, "track.higher_is_better", True) else "lower"))


def _json_file(root, rel, F, fix):
    p = Path(root) / rel
    if not p.exists():
        F.missing("%s does not exist" % rel, fix)
        return None
    try:
        obj = rslib.read_json(p)
    except ValueError as e:
        F.missing("%s is not valid JSON: %s" % (rel, e), fix)
        return None
    if not obj:
        F.missing("%s is empty" % rel, fix)
        return None
    F.ok("%s present" % rel)
    return obj


def check_exp(root, cfg, state, F):
    _json_file(root, "data/manifest.json", F, "prepare the data (rs-data)")
    if (Path(root) / "docs" / "data-card.md").exists():
        F.ok("docs/data-card.md present")
    else:
        F.missing("docs/data-card.md does not exist", "prepare the data (rs-data)")
    if cfg.get("has_learning"):
        split = _json_file(root, "data/split.json", F, "make the split (rs-data)")
        if split is not None and rslib.profile_is(cfg, "data_mode", "public-benchmark"):
            if not (isinstance(split, dict) and split.get("official") is True):
                F.missing("data_mode is public-benchmark but data/split.json is not marked "
                          "\"official\": true", "use the benchmark's official split")


def check_test(root, cfg, state, F, run_ref):
    if state.get("test_opened"):
        F.missing("test set already opened (run %s at %s); it opens only once" % (
            state.get("test_opened_run"), state.get("test_opened_at")),
            "report the existing test result; do not evaluate on test again")
    if not run_ref:
        F.missing("no run given for the test evaluation", "pass --run NNN")
        return
    try:
        d = rslib.resolve_run(root, run_ref)
    except rslib.RSError as e:
        F.missing(str(e), "pick a finished run")
        return
    rec = rslib.load_run(root, d)
    if rec["status"] != "done" or not rec["val"]:
        F.missing("run %s is not done with validation metrics" % rec["id"], "finish the run first")
    elif rec["run"].get("kind") in rslib.FREE_KINDS or not rec["run"].get("code"):
        F.missing("run %s has no plan code (a %s run): the test set is for a coded run" % (
            rec["id"], rec["run"].get("kind")), "re-run it under the plan with a code, then pick that run")
    else:
        F.ok("run %s is done" % rec["name"])


def check_write(root, cfg, state, F):
    exp = Path(root) / "experiments"
    runs = rslib.load_runs(root)
    done = [r for r in runs if r["status"] == "done" and r["val"]]
    if not done:
        F.missing("no finished run with metrics", "run experiments first (rs-exp)")
    else:
        F.ok("%d finished run(s)" % len(done))
    for rel in ("ledger.csv", "REPORT.md"):
        if (exp / rel).exists():
            F.ok("experiments/%s present" % rel)
        else:
            F.missing("experiments/%s does not exist" % rel, "python .rs/bin/rs_ledger.py report")
    if cfg.get("has_learning") and not state.get("test_opened"):
        F.warn("test set not opened yet; final numbers in the paper need it",
               "propose the final run, then ask the user (rs_state.py ask test NNN)")
    if rslib.profile_is(cfg, "goal", "application", "data-product"):
        prod = Path(root) / "products"
        files = [p for p in prod.rglob("*") if p.is_file() and p.name != ".gitkeep"] if prod.exists() else []
        if files:
            F.ok("products/: %d file(s)" % len(files))
        else:
            F.missing("goal is %s but products/ is empty" % cfg.get("goal"), "produce the map (rs-map)")
        if (Path(root) / "docs" / "accuracy.md").exists():
            F.ok("docs/accuracy.md present")
        else:
            F.missing("goal is %s but docs/accuracy.md (map accuracy assessment) is missing"
                      % cfg.get("goal"), "assess map accuracy (rs-valid)")


def check_integrity(root, cfg, state, F):
    test_run = state.get("test_opened_run")
    leaks = []
    for r in rslib.load_runs(root):
        if r["metrics_error"]:
            F.warn("run %s: %s" % (r["id"], r["metrics_error"]), "fix the evaluate script output")
        uses_test = bool(r["test"]) or r["split"] == "test"
        if uses_test and (not state.get("test_opened") or rslib.run_num(test_run) != r["num"]):
            leaks.append(r["id"])
        if r["status"] == "done" and not r["val"] and r["run"].get("kind") != "process":
            F.warn("run %s is marked done but has no metrics.json" % r["id"])
        digest, mfile = r["run"].get("metrics_sha256"), r["dir"] / "metrics.json"
        if digest and (not mfile.exists() or rslib.sha256_file(mfile) != digest):
            F.missing("run %s: metrics.json changed after the run finished" % r["id"],
                      "restore it from the run's own output, or make a new run; numbers come "
                      "from scripts, never from edits")
    if leaks:
        F.missing("test-set metrics found outside the approved test run: %s" % ", ".join(leaks),
                  "remove the leaked evaluation and tell the user; the test set may be compromised")
    else:
        F.ok("no test-set leakage found")


def run_checks(root, step, run_ref=None):
    F = Findings()
    cfg, state = check_setup(root, F)
    if cfg is None or state is None:
        return F
    if step == "all":
        # check what the current stage should already have produced
        stage = state.get("stage", "setup")
        idx = rslib.STAGES.index(stage) if stage in rslib.STAGES else 1
        wanted = {"plan"}
        if idx > rslib.STAGES.index("plan"):
            wanted.add("data")
        if idx > rslib.STAGES.index("data"):
            wanted.add("exp")
        if idx >= rslib.STAGES.index("write"):
            wanted.add("write")
    else:
        wanted = set(ORDER[:ORDER.index(step) + 1])
    if "plan" in wanted:
        check_plan(root, cfg, state, F)
    if "data" in wanted:
        check_data(root, cfg, state, F)
    if "exp" in wanted:
        check_exp(root, cfg, state, F)
    if step == "test":
        check_test(root, cfg, state, F, run_ref)
    if "write" in wanted:
        check_write(root, cfg, state, F)
    check_integrity(root, cfg, state, F)
    return F


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=ORDER + ["all"])
    ap.add_argument("--run", help="run id for the 'test' step")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", help="project root (default: search upward from cwd)")
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    F = run_checks(root, a.step, a.run)
    if a.json:
        print(json.dumps({"step": a.step, "ready": not F.blocked,
                          "items": [{"level": l, "message": m, "fix": f} for l, m, f in F.items]},
                         indent=2, ensure_ascii=False))
    else:
        print("rs_check %s — %s" % (a.step, root))
        tag = {"ok": "[ok]     ", "missing": "[MISSING]", "warn": "[warn]   "}
        for l, m, f in F.items:
            print("  %s %s%s" % (tag[l], m, ("  → %s" % f) if f and l != "ok" else ""))
        n = sum(1 for l, _, _ in F.items if l == "missing")
        print("result: %s" % ("BLOCKED (%d missing)" % n if n else "READY"))
    return 1 if F.blocked else 0


if __name__ == "__main__":
    rslib.cli(main)
