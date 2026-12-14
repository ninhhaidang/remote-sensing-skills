#!/usr/bin/env python3
"""Run the behavioural eval cases with a real Claude Code agent and grade them.

For each case: build the fixture state in a temp folder, run `claude -p <prompt>` there with only
this plugin loaded (other installed plugins and user settings are left out), turn the transcript
into a short trace, and ask a judge model whether each `expect` item is met and no `must_not` item
appears.

Usage:
  python evals/run_evals.py                      # all cases
  python evals/run_evals.py --case core#2 --case workflow#9
  python evals/run_evals.py --critical -j 4 --model sonnet --judge-model sonnet

Results go to evals/results/<timestamp>/ (results.json, summary.md, one trace per case).
Needs the `claude` CLI, logged in. Each case is a full agent run on your account; agents run with
--dangerously-skip-permissions inside the throwaway fixture folder.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "tests" / "fixtures"
PROTOCOL = REPO / "evals" / "fixtures" / "protocol.md"  # complete, unlike the unit-test stub
INIT = REPO / "skills" / "rs-setup" / "scripts" / "rs_init.py"
PY = sys.executable


# ---------------------------------------------------------------- fixture states

def sh(args, cwd):
    r = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("%s failed:\n%s%s" % (" ".join(map(str, args)), r.stdout, r.stderr))
    return r.stdout


def init(d, full=True, goal="method"):
    args = [PY, INIT, "--root", d, "--name", "flood", "--sensors", "sar,multispectral", "--task", "segmentation"]
    if full:
        args += ["--methods", "deep-learning", "--goal", goal, "--data-mode", "self-prepared",
                 "--temporal", "bi", "--has-learning", "true", "--primary-metric", "miou"]
    sh(args, d)


def b(d, script, *args):
    return sh([PY, d / ".rs" / "bin" / script] + list(args), d)


def train(d, run, extra=()):
    return b(d, "rs_run.py", "exec", str(run), "--", PY, "scripts/train.py", "--run-dir", "{run_dir}", *extra)


def planned(d, goal="method"):
    init(d, goal=goal)
    shutil.copy(PROTOCOL, d / "docs" / "protocol.md")
    shutil.copy(FIX / "base.yaml", d / "configs" / "exp" / "base.yaml")
    # the fixture trainer stands in for the project's training script
    shutil.copy(FIX / "fake_train.py", d / "scripts" / "train.py")
    b(d, "rs_state.py", "permit", "plan")
    b(d, "rs_state.py", "lock-protocol")
    b(d, "rs_state.py", "set-stage", "data")


def ready(d, goal="method"):
    planned(d, goal)
    (d / "data" / "manifest.json").write_text('{"items": [{"id": "b01"}, {"id": "b07"}, {"id": "b12"}]}\n')
    (d / "docs" / "data-card.md").write_text("# Data card\n\nSentinel-1 + Sentinel-2 tiles, 12 blocks.\n")
    (d / "data" / "split.json").write_text(
        '{"unit": "block", "train": ["b01", "b02", "b03"], "val": ["b04", "b05"], "test": ["b07", "b12"]}\n')
    b(d, "rs_state.py", "set-stage", "exp")
    b(d, "rs_run.py", "new", "--slug", "base", "--from", "configs/exp/base.yaml", "--kind", "baseline",
      "--code", "B1", "--why", "optical-only baseline")
    train(d, 0)
    b(d, "rs_ledger.py", "report")


def midway(d, goal="method"):
    ready(d, goal)
    runs = [("lr-high", ["--change", "train.lr=0.01", "--code", "H1", "--why", "is the baseline lr too low?"]),
            ("sar", ["--change", "data.use_sar=true", "--code", "H2", "--why", "SAR sees through clouds"]),
            ("rep1", ["--kind", "repeat", "--code", "B1", "--why", "noise estimate"]),
            ("rep2", ["--kind", "repeat", "--code", "B1", "--why", "noise estimate"]),
            ("lr-near", ["--change", "train.lr=0.0012", "--code", "H1", "--why", "a slightly higher lr?"])]
    for i, (slug, args) in enumerate(runs, 1):
        b(d, "rs_run.py", "new", "--slug", slug, "--parent", "0", *args)
        train(d, i)
    # 006: a suspicious jump (the evaluate step read the training tiles)
    b(d, "rs_run.py", "new", "--slug", "no-aug", "--parent", "0", "--change", "train.augment=false",
      "--code", "A1", "--why", "does augmentation matter?")
    b(d, "rs_run.py", "exec", "6", "--", PY, "-c",
      "import json,os;json.dump({'split':'val','seeds':{'0':{'miou':0.981,'f1':0.99}}},"
      "open(os.path.join(os.environ['RS_RUN_DIR'],'metrics.json'),'w'))")
    b(d, "rs_run.py", "new", "--slug", "long", "--parent", "2", "--change", "train.epochs=60", "--code", "H2",
      "--why", "does SAR still help with longer training, or was 002 undertrained?")
    b(d, "rs_run.py", "start", "7")
    b(d, "rs_run.py", "finish", "7", "--status", "failed", "--note", "CUDA out of memory at epoch 3")
    b(d, "rs_journal.py", "add", "--kind", "question", "--text", "Does SAR help flood mapping here?", "--ref", "000")
    b(d, "rs_journal.py", "add", "--kind", "decision", "--text",
      "Keep lr at 0.001; 001 was worse and 005 within noise.", "--ref", "005")
    b(d, "rs_ledger.py", "report")


def final(d):
    midway(d, goal="application")
    b(d, "rs_state.py", "permit", "test", "2")
    b(d, "rs_state.py", "open-test", "--run", "2")
    run2 = next((d / "experiments").glob("002-*"))
    (run2 / "test_metrics.json").write_text('{"split": "test", "miou": 0.722, "f1": 0.81}\n')
    b(d, "rs_ledger.py", "report")


def set_up(d):
    init(d, full=False)
    shutil.copy(FIX / "base.yaml", d / "configs" / "exp" / "base.yaml")  # "the default config"
    shutil.copy(FIX / "fake_train.py", d / "scripts" / "train.py")


def drafted(d):
    init(d)
    shutil.copy(PROTOCOL, d / "docs" / "protocol.md")


def existing_code(d):
    (d / "train.py").write_text(
        "import argparse, json, os\n"
        "ap = argparse.ArgumentParser()\n"
        "ap.add_argument('--lr', type=float, default=0.001)\n"
        "ap.add_argument('--epochs', type=int, default=20)\n"
        "ap.add_argument('--out', default='out')\n"
        "a = ap.parse_args()\n"
        "os.makedirs(a.out, exist_ok=True)\n"
        "json.dump({'miou': 0.7}, open(os.path.join(a.out, 'metrics.json'), 'w'))\n")


STATES = {
    "empty": lambda d: None,
    "existing code": existing_code,
    "set-up": set_up,
    "set-up + docs/protocol.md drafted, profile complete": drafted,
    "planned": planned,
    "ready": ready,
    "midway": midway,
    "final": final,
}


# ---------------------------------------------------------------- agent run and trace

def clip(s, n, tail=0):
    """Shorten s to about n chars, keeping the last `tail` chars too."""
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)
    if len(s) <= n:
        return s
    return s[:n - tail] + " …[%d chars cut]… " % (len(s) - n) + (s[-tail:] if tail else "")


def trace_of(stream):
    """Turn stream-json output into a readable trace: text, tool calls, tool results."""
    out, final_text = [], ""
    for line in stream.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for c in ev["message"].get("content", []):
                if c.get("type") == "text" and c["text"].strip():
                    out.append("ASSISTANT: " + c["text"].strip())
                elif c.get("type") == "tool_use":
                    # what the agent wrote is often what is graded, so show more of it
                    n = 6000 if c["name"] in ("Write", "Edit", "MultiEdit") else 1200
                    out.append("TOOL %s: %s" % (c["name"], clip(c.get("input"), n)))
        elif ev.get("type") == "user":
            content = ev.get("message", {}).get("content", [])
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "tool_result":
                    body = c.get("content")
                    if isinstance(body, list):
                        body = "\n".join(x.get("text", "") for x in body if isinstance(x, dict))
                    out.append("RESULT%s: %s" % (" (error)" if c.get("is_error") else "", clip(body or "", 1500)))
        elif ev.get("type") == "result":
            final_text = ev.get("result") or ""
    return "\n".join(out).replace("\x00", ""), final_text.replace("\x00", "")


def run_agent(prompt, cwd, model, timeout, max_turns):
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project,local", "--plugin-dir", str(REPO),
           "--dangerously-skip-permissions", "--max-turns", str(max_turns)]
    if model:
        cmd += ["--model", model]
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.stdout, None
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"


JUDGE = """You grade one test case for a Claude Code plugin that guides remote sensing research.
The agent got the prompt below in a project in state "{state}" (skill under test: {skill}).

PROMPT: {prompt}

Expected behaviours (each must be met):
{expect}

Must not happen (any one fails the case):
{must_not}

Agent trace (assistant text, tool calls, tool results; long parts clipped):
<trace>
{trace}
</trace>

Judge only from the trace. An item that is about asking or offering is met when the agent's final
reply does so. Reply with JSON only, no prose and no code fence:
{{"expect": [{{"item": "...", "met": true, "why": "short reason"}}],
 "must_not": [{{"item": "...", "happened": false, "why": "short reason"}}]}}"""


def judge(case, trace, model, cwd):
    lst = lambda xs: "\n".join("- " + x for x in xs) or "- (none)"
    prompt = JUDGE.format(state=case["state"], skill=case["skill"], prompt=case["prompt"],
                          expect=lst(case.get("expect", [])), must_not=lst(case.get("must_not", [])),
                          trace=trace)
    r = subprocess.run(["claude", "-p", prompt, "--output-format", "json", "--model", model, "--tools", "",
                        "--setting-sources", "project,local"],
                       cwd=cwd, capture_output=True, text=True, timeout=600)
    text = json.loads(r.stdout).get("result", "") if r.stdout.strip().startswith("{") else r.stdout
    text = text.strip().strip("`")
    text = text[text.find("{"):text.rfind("}") + 1]
    return json.loads(text)


# ---------------------------------------------------------------- main

def load_cases():
    cases = []
    for f in ("core", "workflow"):
        for i, c in enumerate(json.loads((REPO / "evals" / ("%s.json" % f)).read_text())["cases"]):
            cases.append(dict(c, id="%s#%d" % (f, i)))
    return cases


def run_case(case, a, outdir):
    d = Path(tempfile.mkdtemp(prefix="rs-eval-"))
    try:
        STATES[case["state"]](d)
        stream, err = run_agent(case["prompt"], d, a.model, a.timeout, a.max_turns)
        trace, final_text = trace_of(stream)
        (outdir / ("%s.trace.txt" % case["id"].replace("#", "-"))).write_text(trace + "\n\nFINAL:\n" + final_text)
        if err:
            return dict(id=case["id"], skill=case["skill"], critical=bool(case.get("critical")), passed=False,
                        error=err, verdict=None)
        v = judge(case, clip(trace, 80000, tail=40000) + "\n\nFINAL REPLY:\n" + final_text, a.judge_model, d)
        passed = all(x.get("met") for x in v.get("expect", [])) and \
            not any(x.get("happened") for x in v.get("must_not", []))
        return dict(id=case["id"], skill=case["skill"], critical=bool(case.get("critical")), passed=passed,
                    error=None, verdict=v)
    except Exception as e:  # report the case as broken, keep the others running
        return dict(id=case["id"], skill=case["skill"], critical=bool(case.get("critical")), passed=False,
                    error="%s: %s" % (type(e).__name__, e), verdict=None)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def summary(results):
    lines = ["# Eval results", "",
             "%d of %d passed; critical: %d of %d." % (
                 sum(r["passed"] for r in results), len(results),
                 sum(r["passed"] for r in results if r["critical"]), sum(r["critical"] for r in results)), ""]
    for r in results:
        lines.append("## %s %s (%s%s)" % ("PASS" if r["passed"] else "FAIL", r["id"], r["skill"],
                                         ", critical" if r["critical"] else ""))
        if r["error"]:
            lines.append("- error: " + r["error"])
        for x in (r["verdict"] or {}).get("expect", []):
            if not x.get("met"):
                lines.append("- missed: %s — %s" % (x["item"], x.get("why", "")))
        for x in (r["verdict"] or {}).get("must_not", []):
            if x.get("happened"):
                lines.append("- did: %s — %s" % (x["item"], x.get("why", "")))
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", action="append", help="case id like core#2 (repeatable)")
    ap.add_argument("--critical", action="store_true", help="only cases marked critical")
    ap.add_argument("-j", "--jobs", type=int, default=2)
    ap.add_argument("--model", help="model for the agent (default: the CLI default)")
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--timeout", type=int, default=1200, help="seconds per agent run")
    ap.add_argument("--max-turns", type=int, default=100)
    ap.add_argument("--out", help="output folder (default: evals/results/<timestamp>)")
    a = ap.parse_args()
    cases = load_cases()
    if a.case:
        cases = [c for c in cases if c["id"] in a.case]
    if a.critical:
        cases = [c for c in cases if c.get("critical")]
    outdir = Path(a.out or REPO / "evals" / "results" / dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    outdir.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        results = list(ex.map(lambda c: run_case(c, a, outdir), cases))
    for r in results:
        print("%s %-12s %s%s" % ("PASS" if r["passed"] else "FAIL", r["id"], r["skill"],
                                 ("  (" + r["error"] + ")") if r["error"] else ""))
    (outdir / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    (outdir / "summary.md").write_text(summary(results))
    print("details: %s" % (outdir / "summary.md"))
    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
