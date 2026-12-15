"""End-to-end tests for the core runtime scripts.

Run from the repo root with either:
  python -m unittest discover -s tests -v
  python -m pytest tests            (if pytest is installed)

Standard library only. Each test builds a fresh project in a temp directory
with rs_init.py, so it exercises the same .rs/bin copies a real project gets.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "tests" / "fixtures"
INIT = REPO / "skills" / "rs-setup" / "scripts" / "rs_init.py"
GUARD = REPO / "hooks" / "rs_guard.py"
SESSION = REPO / "hooks" / "session_start.py"
sys.path.insert(0, str(REPO / "skills" / "rs-setup" / "scripts"))
import rslib  # noqa: E402


def sh(args, cwd, check=True, stdin=None):
    p = subprocess.run([sys.executable] + [str(a) for a in args], cwd=cwd, capture_output=True,
                       text=True, input=stdin)
    if check and p.returncode != 0:
        raise AssertionError("command failed (%d): %s\nstdout:\n%s\nstderr:\n%s" % (
            p.returncode, " ".join(map(str, args)), p.stdout, p.stderr))
    return p


class Project:
    def __init__(self, goal="method", has_learning="true", data_mode="self-prepared"):
        self.dir = Path(tempfile.mkdtemp(prefix="rs-test-"))
        sh([INIT, "--root", self.dir, "--name", "fixture", "--sensors", "sar,multispectral",
            "--methods", "deep-learning", "--task", "segmentation", "--goal", goal,
            "--data-mode", data_mode, "--temporal", "bi", "--has-learning", has_learning,
            "--primary-metric", "miou"], cwd=self.dir)

    def bin(self, name, *args, check=True, stdin=None):
        return sh([self.dir / ".rs" / "bin" / name] + list(args), cwd=self.dir, check=check, stdin=stdin)

    def ready(self):
        shutil.copy(FIX / "protocol.md", self.dir / "docs" / "protocol.md")
        shutil.copy(FIX / "base.yaml", self.dir / "configs" / "exp" / "base.yaml")
        self.bin("rs_state.py", "permit", "plan")
        self.bin("rs_state.py", "lock-protocol")
        (self.dir / "data" / "manifest.json").write_text('{"items": [{"id": "a"}]}')
        (self.dir / "docs" / "data-card.md").write_text("# data card\n")
        (self.dir / "data" / "split.json").write_text('{"train": ["a"], "val": ["b"], "test": ["c"]}')

    def train(self, run):
        return self.bin("rs_run.py", "exec", run, "--", sys.executable, FIX / "fake_train.py",
                        "--run-dir", "{run_dir}", check=False)

    def rows(self):
        import csv
        with open(self.dir / "experiments" / "ledger.csv", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def state(self):
        return rslib.load_state(self.dir)

    def cleanup(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class YamlLiteTest(unittest.TestCase):
    def test_matches_pyyaml_on_templates(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        for p in [REPO / "skills" / "rs-setup" / "assets" / "config.yaml", FIX / "base.yaml",
                  REPO / "skills" / "rs-setup" / "assets" / "state.yaml"]:
            text = p.read_text()
            self.assertEqual(rslib.load_yaml_text(text, use_pyyaml=False), yaml.safe_load(text), p.name)

    def test_lists_of_maps_and_block_scalars(self):
        text = "a:\n  - name: x\n    v: 1\n  - name: y\n    v: [1, 2]\nb: |\n  line1\n  line2\nc: 'q # not comment'\n"
        self.assertEqual(rslib.load_yaml_text(text, use_pyyaml=False),
                         {"a": [{"name": "x", "v": 1}, {"name": "y", "v": [1, 2]}],
                          "b": "line1\nline2", "c": "q # not comment"})

    def test_plan_codes_ignore_band_names(self):
        text = "- **B1**: optical\n| H2 | sar |\nUse bands B2, B3, B8 for H9.\nA1. ablation\n"
        self.assertEqual(rslib.PLAN_CODE_RE.findall(text), ["B1", "H2", "A1"])

    def test_set_value_keeps_comments(self):
        text = "train:\n  lr: 0.001   # learning rate\n  epochs: 20\nlr: 5\n"
        new, old = rslib.set_yaml_value(text, "train.lr", "0.01")
        self.assertEqual(old, 0.001)
        self.assertIn("  lr: 0.01  # learning rate\n", new)
        self.assertIn("\nlr: 5\n", new)
        with self.assertRaises(rslib.RSError):
            rslib.set_yaml_value(text, "train.missing", "1")
        with self.assertRaises(rslib.RSError):
            rslib.set_yaml_value(text, "train", "1")


class SetupTest(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.cleanup()

    def test_skeleton(self):
        d = self.p.dir
        for rel in [".rs/config.yaml", ".rs/state.yaml", ".rs/bin/rs_run.py", "AGENTS.md", "CLAUDE.md",
                    "journal/INDEX.md", "experiments/ledger.csv", "src/rsproj/__init__.py",
                    "data/raw/.gitkeep", ".gitignore"]:
            self.assertTrue((d / rel).exists(), rel)
        cfg = rslib.load_config(d)
        self.assertEqual(cfg["sensors"], ["sar", "multispectral"])
        self.assertEqual(cfg["track"]["primary_metric"], "miou")
        self.assertEqual(self.p.state()["stage"], "plan")

    def test_rerun_is_safe(self):
        cfg = (self.p.dir / ".rs" / "config.yaml").read_text()
        sh([INIT, "--root", self.p.dir, "--name", "other"], cwd=self.p.dir)
        self.assertEqual(cfg, (self.p.dir / ".rs" / "config.yaml").read_text())
        self.assertEqual(1, (self.p.dir / "AGENTS.md").read_text().count("rs-skills:begin"))
        self.assertEqual("@AGENTS.md\n", (self.p.dir / "CLAUDE.md").read_text())

    def test_checks_block_until_ready(self):
        r = self.p.bin("rs_check.py", "exp", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("docs/protocol.md does not exist", r.stdout)
        r = self.p.bin("rs_run.py", "new", "--slug", "b", "--from", "configs/exp/base.yaml", "--code", "B1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.p.ready()
        self.assertEqual(self.p.bin("rs_check.py", "exp").returncode, 0)

    def test_public_benchmark_needs_official_split(self):
        q = Project(data_mode="public-benchmark")
        try:
            q.ready()
            r = q.bin("rs_check.py", "exp", check=False)
            self.assertIn("official", r.stdout)
            (q.dir / "data" / "split.json").write_text('{"official": true, "train": [1]}')
            self.assertEqual(q.bin("rs_check.py", "exp").returncode, 0)
        finally:
            q.cleanup()


class ExploreFirstTest(unittest.TestCase):
    """Setup asks for three fields; runs before a locked plan are probes; locking needs the rest."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="rs-test-"))
        sh([INIT, "--root", self.dir, "--name", "lite", "--sensors", "sar", "--task", "segmentation"],
           cwd=self.dir)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def bin(self, name, *args, check=True):
        return sh([self.dir / ".rs" / "bin" / name] + list(args), cwd=self.dir, check=check)

    def test_minimal_setup_then_probe_then_lock(self):
        r = self.bin("rs_check.py", "setup")
        self.assertIn("not set yet: methods, goal, data_mode, temporal, has_learning", r.stdout)
        self.assertIsNone(rslib.load_config(self.dir)["goal"])
        shutil.copy(FIX / "base.yaml", self.dir / "configs" / "exp" / "base.yaml")
        r = self.bin("rs_run.py", "new", "--slug", "look", "--from", "configs/exp/base.yaml",
                     "--why", "first look")
        self.assertIn("creating a probe", r.stdout)
        self.assertEqual(rslib.read_json(next((self.dir / "experiments").glob("000-*")) / "run.json")["kind"],
                         "probe")
        shutil.copy(FIX / "protocol.md", self.dir / "docs" / "protocol.md")
        r = self.bin("rs_state.py", "lock-protocol", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("before locking", r.stdout + r.stderr)
        self.assertIn("'goal' is not set", self.bin("rs_check.py", "data", check=False).stdout)
        cfg = self.dir / ".rs" / "config.yaml"
        text = cfg.read_text()
        for k, v in (("methods", "[deep-learning]"), ("goal", "method"), ("data_mode", "self-prepared"),
                     ("temporal", "bi"), ("has_learning", "true"), ("track.primary_metric", "miou")):
            text, _ = rslib.set_yaml_value(text, k, v)
        cfg.write_text(text)
        r = self.bin("rs_state.py", "lock-protocol", check=False)
        self.assertIn("no permit", r.stderr)  # the agent cannot lock on its own
        self.bin("rs_state.py", "permit", "plan")
        self.bin("rs_state.py", "lock-protocol")
        self.assertEqual(self.bin("rs_check.py", "data").returncode, 0)


class RunTest(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.p.ready()
        self.p.bin("rs_run.py", "new", "--slug", "base", "--from", "configs/exp/base.yaml", "--code", "B1")
        self.assertEqual(self.p.train(0).returncode, 0)

    def tearDown(self):
        self.p.cleanup()

    def test_one_change_rule(self):
        b = self.p.bin
        r = b("rs_run.py", "new", "--slug", "two", "--parent", "0", "--change", "train.lr=0.01",
              "--change", "data.use_sar=true", "--code", "H2", check=False)
        self.assertIn("exactly one parameter", r.stderr)
        r = b("rs_run.py", "new", "--slug", "same", "--parent", "0", "--change", "train.lr=0.001",
              "--code", "H1", check=False)
        self.assertIn("does not change anything", r.stderr)
        r = b("rs_run.py", "new", "--slug", "nokey", "--parent", "0", "--change", "train.nope=1",
              "--code", "H1", check=False)
        self.assertIn("not found", r.stderr)
        r = b("rs_run.py", "new", "--slug", "badcode", "--parent", "0", "--change", "train.lr=0.01",
              "--code", "H9", check=False)
        self.assertIn("not in docs/protocol.md", r.stderr)
        b("rs_run.py", "new", "--slug", "bundle", "--parent", "0", "--kind", "bundle", "--change",
          "train.lr=0.01", "--change", "data.use_sar=true", "--code", "H2", "--why", "check interaction")
        b("rs_run.py", "new", "--slug", "lr", "--parent", "0", "--change", "train.lr=0.01", "--code", "H1")
        r = b("rs_run.py", "new", "--slug", "lr2", "--parent", "0", "--change", "train.lr=0.01",
              "--code", "H1", check=False)
        self.assertIn("already applies the same change", r.stderr)
        cfg = rslib.load_yaml(rslib.resolve_run(self.p.dir, 2) / "config.yaml")
        self.assertEqual(cfg["train"]["lr"], 0.01)
        self.assertEqual(self.p.state()["stage"], "exp")

    def test_regressions(self):
        b, d = self.p.bin, self.p.dir
        # a sweep with one bad value creates nothing
        r = b("rs_run.py", "sweep", "--slug", "lr", "--parent", "0", "--param", "train.lr",
              "--values", "1e-4,0.001,1e-2", "--code", "H1", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(rslib.run_dirs(d)), 1)
        # floats are written so that PyYAML also reads a number ('3e-4' is a string there)
        b("rs_run.py", "new", "--slug", "lr", "--parent", "0", "--change", "train.lr=3e-4", "--code", "H1")
        self.assertIn("lr: 0.0003", (rslib.resolve_run(d, 1) / "config.yaml").read_text())
        self.assertEqual(rslib.yaml_float(1e-5), "1.0e-05")
        # a half-written metrics.json does not leave the run stuck in 'running'
        b("rs_run.py", "start", "1")
        (rslib.resolve_run(d, 1) / "metrics.json").write_text('{"split": "val", "metrics": {"miou": 0.7')
        r = b("rs_run.py", "finish", "1", "--status", "done", check=False)
        self.assertIn("not valid JSON", r.stderr)
        b("rs_run.py", "finish", "1", "--status", "failed")
        self.assertEqual(rslib.load_run(d, rslib.resolve_run(d, 1))["status"], "failed")
        # the metric that decides verdicts is locked together with the protocol
        cfgp = d / ".rs" / "config.yaml"
        text, _ = rslib.set_yaml_value(cfgp.read_text(), "track.higher_is_better", "false")
        cfgp.write_text(text)
        r = b("rs_check.py", "exp", check=False)
        self.assertIn("changed after the protocol was locked", r.stdout)
        b("rs_state.py", "permit", "amend")
        b("rs_state.py", "unlock-protocol", "--reason", "metric direction was wrong from the start")
        b("rs_state.py", "lock-protocol")
        b("rs_check.py", "exp")
        # a band table outside the Plan section defines no codes
        self.assertEqual(rslib.protocol_codes(d), ["B1", "H1", "H2", "A1"])
        (d / "docs" / "protocol.md").write_text(
            "## Data\n| B8 | NIR |\n## 6. Plan\n| B1 | base |\n## Compute\n- A9: x\n")
        self.assertEqual(rslib.protocol_codes(d), ["B1"])

    def test_ledger_noise_and_verdicts(self):
        b = self.p.bin
        b("rs_run.py", "new", "--slug", "sar", "--parent", "0", "--change", "data.use_sar=true", "--code", "H2")
        b("rs_run.py", "new", "--slug", "lr", "--parent", "0", "--change", "train.lr=0.0011", "--code", "H1")
        self.p.train(1)
        self.p.train(2)
        rows = {r["id"]: r for r in self.p.rows()}
        self.assertEqual(rows["001"]["verdict"], "better")
        self.assertEqual(rows["001"]["noise_source"], "seeds")
        self.assertEqual(rows["002"]["verdict"], "within-noise")
        b("rs_run.py", "new", "--slug", "rep", "--parent", "0", "--kind", "repeat", "--code", "B1", "--why", "noise")
        self.p.train(3)
        rows = {r["id"]: r for r in self.p.rows()}
        self.assertEqual(rows["001"]["noise_source"], "repeats")
        self.assertIn("add repeats of the baseline to reach 3", b("rs_status.py").stdout)
        b("rs_state.py", "permit", "amend")
        b("rs_state.py", "unlock-protocol", "--reason", "test: set the noise floor by hand")
        # config noise wins
        cfgp = self.p.dir / ".rs" / "config.yaml"
        text, _ = rslib.set_yaml_value(cfgp.read_text(), "track.noise", "{miou: 0.05}")
        cfgp.write_text(text)
        b("rs_state.py", "lock-protocol")
        b("rs_ledger.py", "report")
        rows = {r["id"]: r for r in self.p.rows()}
        self.assertEqual(rows["001"]["verdict"], "within-noise")
        self.assertEqual(rows["001"]["noise_source"], "config")
        rep = (self.p.dir / "experiments" / "REPORT.md").read_text()
        for s in ["## Best runs", "## Plan coverage", "## Lineage", "## Test set", "data.use_sar"]:
            self.assertIn(s, rep)

    def test_sweep_and_failed_run(self):
        b = self.p.bin
        r = b("rs_run.py", "sweep", "--slug", "lr", "--parent", "0", "--param", "train.lr",
              "--values", "0.0001,0.01", "--code", "H1")
        self.assertIn("sweep S001", r.stdout)
        self.p.train(1)
        b("rs_run.py", "start", "2")
        b("rs_run.py", "finish", "2", "--status", "failed", "--note", "OOM")
        r = b("rs_run.py", "finish", "2", "--status", "done", check=False)
        self.assertIn("already", r.stderr)
        rows = {r["id"]: r for r in self.p.rows()}
        self.assertEqual(rows["001"]["kind"], "sweep")
        self.assertEqual(rows["002"]["status"], "failed")
        r = b("rs_run.py", "exec", "2", "--", "true", check=False)
        self.assertIn("only planned runs can start", r.stderr)

    def test_reader_friendly_report_and_run_pages(self):
        b = self.p.bin
        for i in (1, 2, 3):
            b("rs_run.py", "new", "--slug", "rep%d" % i, "--parent", "0", "--kind", "repeat", "--code", "B1",
              "--why", "noise estimate")
            self.p.train(i)
        b("rs_run.py", "new", "--slug", "sar", "--parent", "0", "--change", "data.use_sar=true", "--code", "H2",
          "--why", "SAR sees through clouds")
        self.p.train(4)
        b("rs_run.py", "new", "--slug", "quick", "--parent", "0", "--change", "train.epochs=5", "--why", "quick look")
        b("rs_ledger.py", "report")
        page = (rslib.resolve_run(self.p.dir, 4) / "README.md").read_text()
        self.assertIn("data.use_sar: false → true, starting from run 000-base", page)
        self.assertIn("Why:** SAR sees through clouds", page)
        self.assertIn("better than its parent, beyond the noise** [better]", page)
        self.assertIn("exploration (probe)", (rslib.resolve_run(self.p.dir, 5) / "README.md").read_text())
        rep = (self.p.dir / "experiments" / "REPORT.md").read_text()
        short = rep[rep.index("## In short"):rep.index("## Best runs")]
        self.assertIn("Best so far: run 004-sar", short)
        self.assertIn("Helped, beyond the noise: data.use_sar: false → true (run 004)", short)
        self.assertIn("1 probe(s), 3 repeat(s)", short)

    def test_done_requires_metrics(self):
        b = self.p.bin
        b("rs_run.py", "new", "--slug", "x", "--parent", "0", "--change", "train.epochs=5", "--code", "H1")
        r = b("rs_run.py", "exec", "1", "--", sys.executable, "-c", "print('no metrics')", check=False)
        self.assertEqual(r.returncode, 1)
        info = json.loads((rslib.resolve_run(self.p.dir, 1) / "run.json").read_text())
        self.assertEqual(info["status"], "failed")
        self.assertIn("no metrics.json", info["note"])

    def test_test_set_once_and_leak_detection(self):
        b = self.p.bin
        r = b("rs_state.py", "open-test", "--run", "0", check=False)
        self.assertIn("no permit", r.stderr)
        b("rs_state.py", "permit", "test", "5")
        r = b("rs_state.py", "open-test", "--run", "0", check=False)
        self.assertIn("not 0", r.stderr)
        leak = rslib.resolve_run(self.p.dir, 0) / "test_metrics.json"
        leak.write_text('{"split": "test", "miou": 0.7}')
        r = b("rs_check.py", "all", check=False)
        self.assertIn("test-set metrics found outside", r.stdout)
        leak.unlink()
        b("rs_state.py", "permit", "test", "000")
        b("rs_state.py", "open-test", "--run", "0", "--approved-by", "Hai")
        self.assertFalse((self.p.dir / ".rs" / "permit.json").exists())
        leak.write_text('{"split": "test", "miou": 0.7}')
        self.assertEqual(b("rs_check.py", "all").returncode, 0)
        b("rs_state.py", "permit", "test")
        r = b("rs_state.py", "open-test", "--run", "0", "--approved-by", "Hai", check=False)
        self.assertIn("opens only once", r.stdout)

    def test_protocol_change_blocks_until_recorded(self):
        b = self.p.bin
        with open(self.p.dir / "docs" / "protocol.md", "a") as f:
            f.write("\n- **H3**: new idea\n")
        r = b("rs_run.py", "new", "--slug", "x", "--parent", "0", "--change", "train.epochs=5",
              "--code", "H1", check=False)
        self.assertIn("changed after it was locked", r.stderr)
        b("rs_state.py", "permit", "amend")
        b("rs_state.py", "unlock-protocol", "--reason", "Add H3 after reviewing the baseline errors")
        b("rs_state.py", "lock-protocol")
        b("rs_run.py", "new", "--slug", "x", "--parent", "0", "--change", "train.epochs=5", "--code", "H3")
        ds = [e for e in rslib.parse_journal(self.p.dir) if e["kind"] == "decision"]
        self.assertTrue(any("Add H3" in e["text"] for e in ds))


class JournalAndQueryTest(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.p.ready()
        b = self.p.bin
        b("rs_run.py", "new", "--slug", "base", "--from", "configs/exp/base.yaml", "--code", "B1")
        self.p.train(0)
        b("rs_run.py", "sweep", "--slug", "lr", "--parent", "0", "--param", "train.lr",
          "--values", "0.0001,0.0003,0.003,0.01", "--code", "H1")
        for i in range(1, 5):
            self.p.train(i)

    def tearDown(self):
        self.p.cleanup()

    def test_journal_ids_index_and_answers(self):
        b = self.p.bin
        b("rs_journal.py", "add", "--kind", "question", "--text", "Does SAR help?", "--ref", "000")
        b("rs_journal.py", "add", "--kind", "lesson", "--text", "### looks like a header\nbody")
        r = b("rs_journal.py", "add", "--kind", "answer", "--text", "x", check=False)
        self.assertIn("needs --ref Q", r.stderr)
        idx = (self.p.dir / "journal" / "INDEX.md").read_text()
        self.assertIn("## Open questions\n\n- **Q1**", idx)
        b("rs_journal.py", "add", "--kind", "answer", "--text", "Yes, see 002", "--ref", "Q1")
        idx = (self.p.dir / "journal" / "INDEX.md").read_text()
        self.assertIn("## Open questions\n\n_none_", idx)
        self.assertIn("answered", idx)
        es = rslib.parse_journal(self.p.dir)
        lesson = [e for e in es if e["kind"] == "lesson"][0]
        self.assertEqual(lesson["id"], "L1")
        self.assertIn("#### looks like a header", lesson["text"])

    def test_summary_cycle(self):
        b = self.p.bin
        self.assertIn("summary due: yes (5", b("rs_journal.py", "due").stdout)
        facts = b("rs_journal.py", "facts").stdout
        self.assertIn("004-lr-0.01", facts)
        b("rs_journal.py", "summary", "--text", "lr sweep: nothing beyond noise")
        self.assertIn("summary due: no (0", b("rs_journal.py", "due").stdout)
        self.assertEqual(self.p.state()["last_summary_count"], 5)

    def test_status_and_queries(self):
        b = self.p.bin
        st = b("rs_status.py").stdout
        self.assertIn("[recorded] best miou", st)
        self.assertIn("[inferred] next:", st)
        self.assertIn("H2", st)  # uncovered plan code
        brief = b("rs_status.py", "--brief").stdout
        self.assertLessEqual(len(brief.splitlines()), 8)
        self.assertIn("train.lr", b("rs_query.py", "param", "train.lr").stdout)
        self.assertIn("config differences (1)", b("rs_query.py", "compare", "1", "2").stdout)
        self.assertIn("## Lineage of 003", b("rs_query.py", "lineage", "3").stdout)
        self.assertIn("## 000-base", b("rs_query.py", "run", "0").stdout)
        self.assertIn("source:", b("rs_query.py", "code", "H1").stdout)
        out = b("rs_query.py", "runs", "--sort", "miou", "--top", "2").stdout
        self.assertIn("2 run(s)", out)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.p.ready()
        (self.p.dir / "data" / "raw" / "s1.tif").write_text("x")

    def tearDown(self):
        self.p.cleanup()

    def guard(self, tool, **inp):
        payload = {"tool_name": tool, "tool_input": inp, "cwd": str(self.p.dir)}
        return subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload),
                              capture_output=True, text=True).returncode

    def test_write_tools(self):
        self.assertEqual(self.guard("Edit", file_path="journal/INDEX.md"), 2)
        self.assertEqual(self.guard("Write", file_path="journal/2099-01-01.md"), 2)
        self.assertEqual(self.guard("Edit", file_path="docs/protocol.md"), 2)
        self.assertEqual(self.guard("Edit", file_path=".rs/state.yaml"), 2)
        self.assertEqual(self.guard("Write", file_path="experiments/000-x/metrics.json"), 2)
        self.assertEqual(self.guard("Edit", file_path="data/raw/s1.tif"), 2)
        self.assertEqual(self.guard("Write", file_path="data/raw/new.tif"), 0)
        self.assertEqual(self.guard("Edit", file_path="src/rsproj/data/io.py"), 0)
        self.assertEqual(self.guard("Edit", file_path="configs/exp/base.yaml"), 0)
        self.assertEqual(self.guard("Edit", file_path="/etc/hosts"), 0)
        self.p.bin("rs_state.py", "permit", "amend")
        self.p.bin("rs_state.py", "unlock-protocol", "--reason", "testing the guard on unlock")
        self.assertEqual(self.guard("Edit", file_path="docs/protocol.md"), 0)

    def test_bash(self):
        self.assertEqual(self.guard("Bash", command="rm -f data/raw/s1.tif"), 2)
        self.assertEqual(self.guard("Bash", command="mv data/raw/s1.tif data/proc/"), 2)
        self.assertEqual(self.guard("Bash", command="echo x >> journal/2026-01-01.md"), 2)
        self.assertEqual(self.guard("Bash", command="sed -i 's/a/b/' docs/protocol.md"), 2)
        self.assertEqual(self.guard("Bash", command="ls && echo 1 > experiments/ledger.csv"), 2)
        self.assertEqual(self.guard("Bash", command="cat journal/INDEX.md > /tmp/x.md"), 0)
        self.assertEqual(self.guard("Bash", command="cp /tmp/a.tif data/raw/b.tif"), 0)
        self.assertEqual(self.guard("Bash", command="python .rs/bin/rs_journal.py add --kind note --text 'a > journal/x'"), 0)
        self.assertEqual(self.guard("Bash", command="python scripts/run.py 2>&1 | tee experiments/000-x/log.txt"), 0)
        # adding into the folder is allowed; overwriting, folder removal, cd and .rs/bin are not
        self.assertEqual(self.guard("Bash", command="cp /tmp/a.tif data/raw/"), 0)
        self.assertEqual(self.guard("Bash", command="cp /tmp/s1.tif data/raw/"), 2)
        self.assertEqual(self.guard("Bash", command="curl -o data/raw/s1.tif http://example.org/x"), 2)
        self.assertEqual(self.guard("Bash", command="rm -rf data"), 2)
        self.assertEqual(self.guard("Bash", command="rm -rf experiments"), 2)
        self.assertEqual(self.guard("Bash", command="cd journal && rm INDEX.md"), 2)
        self.assertEqual(self.guard("Bash", command="rm .rs/bin/rslib.py"), 2)
        self.assertEqual(self.guard("Bash", command="rm -rf data/proc/tmp"), 0)

    def test_only_the_user_grants_a_lock(self):
        prompt = REPO / "hooks" / "rs_prompt.py"
        permit = self.p.dir / ".rs" / "permit.json"

        def say(text):
            return subprocess.run([sys.executable, str(prompt)], capture_output=True, text=True,
                                  input=json.dumps({"prompt": text, "cwd": str(self.p.dir)})).stdout
        self.assertEqual(say("please lock the plan"), "")
        self.assertFalse(permit.exists())
        self.assertIn("permit recorded", say("/rs-lock test 000"))
        self.assertEqual(json.loads(permit.read_text())["arg"], "000")
        self.assertIn("permit recorded", say("/remote-sensing-skills:rs-lock amend metric was wrong"))
        self.assertIn("needs one of", say("/rs-lock now"))
        self.assertEqual(self.guard("Write", file_path=str(permit), content="{}"), 2)
        self.assertEqual(self.guard("Bash", command="python .rs/bin/rs_state.py permit plan"), 2)
        self.assertEqual(self.guard("Bash", command="echo '{}' | python3 hooks/rs_prompt.py"), 2)
        self.assertEqual(self.guard("Bash", command="python .rs/bin/rs_state.py lock-protocol"), 0)
        self.assertEqual(self.guard("Edit", file_path=str(self.p.dir / "experiments" / "000-base" / "README.md")), 2)

    def test_outside_project_and_session_start(self):
        payload = {"tool_name": "Edit", "tool_input": {"file_path": "/tmp/journal/x.md"}, "cwd": "/tmp"}
        r = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        r = subprocess.run([sys.executable, str(SESSION)], input=json.dumps({"cwd": str(self.p.dir / "src")}),
                           capture_output=True, text=True)
        self.assertIn("project detected", r.stdout)
        self.assertIn("[recorded]", r.stdout)
        self.assertNotIn("refresh it", r.stdout)
        (self.p.dir / ".rs" / "bin" / "VERSION").write_text("remote-sensing-skills 0.0.1\n")
        r = subprocess.run([sys.executable, str(SESSION)], input=json.dumps({"cwd": str(self.p.dir)}),
                           capture_output=True, text=True)
        self.assertIn(".rs/bin refreshed", r.stdout)
        self.assertNotEqual("remote-sensing-skills 0.0.1",
                            (self.p.dir / ".rs" / "bin" / "VERSION").read_text().strip())
        r = subprocess.run([sys.executable, str(SESSION)], input=json.dumps({"cwd": tempfile.gettempdir()}),
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")


class FlexibleUseTest(unittest.TestCase):
    """A plain yes confirms a request; process runs; new keys; placeholders; adopt; open values."""

    def setUp(self):
        self.p = Project()
        shutil.copy(FIX / "base.yaml", self.p.dir / "configs" / "exp" / "base.yaml")

    def tearDown(self):
        self.p.cleanup()

    def say(self, text):
        return subprocess.run([sys.executable, str(REPO / "hooks" / "rs_prompt.py")], capture_output=True,
                              text=True, input=json.dumps({"prompt": text, "cwd": str(self.p.dir)})).stdout

    def test_plain_yes_confirms_a_request(self):
        b, permit = self.p.bin, self.p.dir / ".rs" / "permit.json"
        self.assertIn("does not exist", b("rs_state.py", "ask", "plan", check=False).stderr)
        shutil.copy(FIX / "protocol.md", self.p.dir / "docs" / "protocol.md")
        b("rs_state.py", "ask", "plan")
        self.assertIn("cancelled", self.say("ok but change the metric first"))
        self.assertFalse(permit.exists())
        self.assertEqual(self.say("đồng ý"), "")  # the request was used up by the previous answer
        self.assertNotEqual(b("rs_state.py", "lock-protocol", check=False).returncode, 0)
        b("rs_state.py", "ask", "plan")
        self.assertIn("permit recorded", self.say("Đồng ý, khóa đi"))
        b("rs_state.py", "lock-protocol")
        self.assertTrue(self.p.state()["protocol_locked"])
        guard = subprocess.run([sys.executable, str(GUARD)], capture_output=True, text=True, input=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": "python .rs/bin/rs_state.py ask test 000"},
             "cwd": str(self.p.dir)}))
        self.assertEqual(guard.returncode, 0)  # asking is the agent's; granting is not

    def test_process_run_needs_no_plan_and_no_metrics(self):
        b = self.p.bin
        b("rs_run.py", "new", "--slug", "tiles", "--kind", "process", "--from", "configs/exp/base.yaml")
        r = self.p.bin("rs_run.py", "exec", "0", "--", sys.executable, "-c", "print('tiles written')")
        self.assertIn("done", r.stdout)
        page = (rslib.resolve_run(self.p.dir, 0) / "README.md").read_text()
        self.assertIn("processing", page)
        self.assertNotIn("no metrics.json", b("rs_check.py", "all", check=False).stdout)

    def test_new_key_placeholders_and_metrics_elsewhere(self):
        b = self.p.bin
        r = b("rs_run.py", "new", "--slug", "x", "--from", "configs/exp/base.yaml", "--change",
              "train.warmup=5", "--why", "try warmup", check=False)
        self.assertIn("--change +train.warmup=5", r.stderr)
        b("rs_run.py", "new", "--slug", "warm", "--from", "configs/exp/base.yaml", "--change",
          "+train.warmup=5", "--why", "try warmup")
        d = rslib.resolve_run(self.p.dir, 0)
        self.assertEqual(rslib.load_yaml(d / "config.yaml")["train"]["warmup"], 5)
        script = "import json,sys; json.dump({'miou': float(sys.argv[1]) * int(sys.argv[2])}, open('m.json', 'w'))"
        b("rs_run.py", "exec", "0", "--metrics", "m.json", "--", sys.executable, "-c", script,
          "{train.lr}", "{train.warmup}")
        rec = rslib.load_run(self.p.dir, d)
        self.assertEqual(rec["status"], "done")
        self.assertAlmostEqual(rec["val"]["miou"]["mean"], 0.005)
        r = b("rs_run.py", "sweep", "--slug", "lr", "--parent", "0", "--param", "train.lr",
              "--values", "0.01,0.1")  # before a plan, a sweep is a set of probes
        self.assertEqual(rslib.read_json(rslib.resolve_run(self.p.dir, 1) / "run.json")["kind"], "probe")

    def test_adopt_keeps_the_existing_layout(self):
        d = Path(tempfile.mkdtemp(prefix="rs-test-"))
        try:
            (d / "train.py").write_text("print('own code')\n")
            sh([INIT, "--root", d, "--sensors", "sar", "--task", "segmentation", "--adopt"], cwd=d)
            self.assertFalse((d / "src").exists())
            self.assertFalse((d / "configs").exists())
            self.assertTrue((d / ".rs" / "bin" / "rs_run.py").exists())
            text = (d / "AGENTS.md").read_text()
            self.assertIn("keeps its own layout", text)
            self.assertNotIn("<!-- if:", text)
            self.assertNotIn("src/rsproj", text)
            self.assertNotIn("keeps its own layout", (self.p.dir / "AGENTS.md").read_text())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_open_profile_values(self):
        q = Project(data_mode="cloud,public-benchmark")
        try:
            cfgp = q.dir / ".rs" / "config.yaml"
            text, _ = rslib.set_yaml_value(cfgp.read_text(), "goal", "thesis")
            cfgp.write_text(text)
            r = q.bin("rs_check.py", "setup")
            self.assertIn("goal thesis is not one the skills branch on", r.stdout)
            self.assertEqual(rslib.load_config(q.dir)["data_mode"], ["cloud", "public-benchmark"])
            q.ready()
            self.assertIn("official", q.bin("rs_check.py", "exp", check=False).stdout)
        finally:
            q.cleanup()


class AnyHarnessTest(unittest.TestCase):
    """Without hooks: quoted confirmations, script-side integrity checks, any skills folder."""

    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.cleanup()

    def test_quoted_confirmation_without_hooks(self):
        b = self.p.bin
        shutil.copy(FIX / "protocol.md", self.p.dir / "docs" / "protocol.md")
        r = b("rs_state.py", "permit", "plan", "--quote", "đồng ý", check=False)
        self.assertIn("not the user's plain yes", r.stderr)  # nothing was asked
        b("rs_state.py", "ask", "plan")
        r = b("rs_state.py", "permit", "plan", "--quote", "ok but change the metric first", check=False)
        self.assertIn("not the user's plain yes", r.stderr)
        r = b("rs_state.py", "permit", "plan", "--quote", "đồng ý", check=False)
        self.assertIn("not the user's plain yes", r.stderr)  # the non-yes cancelled the request
        b("rs_state.py", "ask", "plan")
        b("rs_state.py", "permit", "plan", "--quote", "Đồng ý, khóa đi")
        self.assertFalse((self.p.dir / ".rs" / "permit_request.json").exists())
        b("rs_state.py", "lock-protocol")
        journal = "".join(f.read_text() for f in (self.p.dir / "journal").glob("2*.md"))
        self.assertIn("\u00abĐồng ý, khóa đi\u00bb (quoted by the agent)", journal)
        b("rs_state.py", "permit", "test", "--quote", "/rs-lock test 000")  # typed by the user
        self.assertEqual(rslib.read_json(self.p.dir / ".rs" / "permit.json")["arg"], "000")

    def test_edited_metrics_are_caught_without_the_guard(self):
        self.p.ready()
        shutil.copy(FIX / "base.yaml", self.p.dir / "configs" / "exp" / "base.yaml")
        self.p.bin("rs_run.py", "new", "--slug", "base", "--from", "configs/exp/base.yaml", "--code", "B1")
        self.p.train(0)
        self.assertEqual(self.p.bin("rs_check.py", "all").returncode, 0)
        m = rslib.resolve_run(self.p.dir, 0) / "metrics.json"
        m.write_text(m.read_text().replace("0.6", "0.9"))
        r = self.p.bin("rs_check.py", "all", check=False)
        self.assertIn("metrics.json changed after the run finished", r.stdout)

    def test_skills_installed_in_any_folder(self):
        d = Path(tempfile.mkdtemp(prefix="rs-test-"))
        try:
            skills = d / "agent-home" / "my-skills"  # e.g. .agents/skills, ~/.cursor/skills
            shutil.copytree(REPO / "skills", skills)
            proj = d / "proj"
            proj.mkdir()
            sh([skills / "rs-setup" / "scripts" / "rs_init.py", "--root", proj, "--sensors", "sar",
                "--task", "segmentation"], cwd=proj)
            self.assertEqual((proj / ".rs" / "bin" / "SOURCE").read_text().strip(), str(skills.resolve()))
            self.assertEqual(sh([proj / ".rs" / "bin" / "rs_status.py", "--brief"], cwd=proj).stdout.count("refresh"), 0)
            lib = skills / "rs-setup" / "scripts" / "rslib.py"  # the skills are upgraded
            lib.write_text(lib.read_text().replace('VERSION = "%s"' % rslib.VERSION, 'VERSION = "9.9.9"'))
            out = sh([proj / ".rs" / "bin" / "rs_status.py", "--brief"], cwd=proj).stdout
            self.assertIn("installed skills are 9.9.9: refresh it first", out)
            fresh = d / "fresh"
            fresh.mkdir()
            r = sh([skills / "rs-setup" / "scripts" / "rs_init.py", "--root", fresh, "--sensors", "sar",
                    "--task", "segmentation", "--project-hooks"], cwd=fresh, check=False)
            self.assertIn("Claude Code plugin install", r.stderr)
            self.assertEqual(list(fresh.iterdir()), [])  # refused before anything was written
        finally:
            shutil.rmtree(d, ignore_errors=True)


class EvidenceGuardsTest(unittest.TestCase):
    """Checks that hold in the scripts themselves, so they hold in every harness."""

    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.cleanup()

    def test_no_lock_without_a_primary_metric(self):
        cfg = self.p.dir / ".rs" / "config.yaml"
        cfg.write_text(re.sub(r"primary_metric: \S+", "primary_metric: null", cfg.read_text()))
        shutil.copy(FIX / "protocol.md", self.p.dir / "docs" / "protocol.md")
        r = self.p.bin("rs_state.py", "ask", "plan", check=False)
        self.assertIn("set track.primary_metric", r.stderr)

    def test_closed_runs_keep_their_metrics(self):
        b = self.p.bin
        self.p.ready()
        b("rs_run.py", "new", "--slug", "base", "--from", "configs/exp/base.yaml", "--code", "B1")
        self.p.train(0)
        m = rslib.resolve_run(self.p.dir, 0) / "metrics.json"
        before = m.read_text()
        (self.p.dir / "other.json").write_text('{"miou": 0.99, "split": "val"}')
        r = b("rs_run.py", "finish", "0", "--status", "done", "--metrics", "other.json", check=False)
        self.assertIn("already 'done'", r.stderr)
        self.assertEqual(before, m.read_text())

    def test_exec_refuses_an_earlier_runs_metrics_file(self):
        shutil.copy(FIX / "base.yaml", self.p.dir / "configs" / "exp" / "base.yaml")
        old = self.p.dir / "out.json"
        old.write_text('{"miou": 0.5, "split": "val"}')
        os.utime(old, (time.time() - 100, time.time() - 100))
        self.p.bin("rs_run.py", "new", "--slug", "p", "--from", "configs/exp/base.yaml", "--why", "try")
        self.p.bin("rs_run.py", "exec", "0", "--metrics", "out.json", "--", sys.executable, "-c", "pass",
                   check=False)
        info = json.loads((rslib.resolve_run(self.p.dir, 0) / "run.json").read_text())
        self.assertEqual(info["status"], "failed")
        self.assertIn("not written by this run", info["note"])

    def test_test_set_is_for_a_coded_run(self):
        b = self.p.bin
        self.p.ready()
        b("rs_run.py", "new", "--slug", "p", "--from", "configs/exp/base.yaml", "--why", "try")
        self.p.train(0)
        b("rs_state.py", "permit", "test", "000")
        r = b("rs_state.py", "open-test", "--run", "0", check=False)
        self.assertIn("the test set is for a coded run", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
