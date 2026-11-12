"""Repo-wide structural contract: every skill is well-formed and the examples in the docs work."""
import ast
import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
sys.path.insert(0, str(SKILLS / "rs-setup" / "scripts"))
sys.path.insert(0, str(SKILLS / "rs-valid" / "scripts"))
import rs_accuracy  # noqa: E402
import rs_init  # noqa: E402
import rslib  # noqa: E402

# The six fields of the Agent Skills specification, plus the three Claude Code fields this plugin
# relies on for "only the user invokes" and "hidden from the command list".
SPEC = {"name", "description", "license", "compatibility", "allowed-tools", "metadata"}
CLAUDE_CODE = {"argument-hint", "disable-model-invocation", "user-invocable"}


def frontmatter(path):
    """Top-level keys of a SKILL.md frontmatter; 'metadata' becomes a dict of its indented keys."""
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), "%s has no frontmatter" % path
    out, block = {}, None
    for line in text[4:].split("\n---\n", 1)[0].splitlines():
        if line.startswith("  ") and block is not None:
            k, v = line.strip().split(":", 1)
            out[block][k] = v.strip()
        else:
            k, v = line.split(":", 1)
            block = k if not v.strip() else None
            out[k] = {} if block else v.strip()
    return out


def skill_dirs():
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


class Skills(unittest.TestCase):
    def test_frontmatter(self):
        for d in skill_dirs():
            fm = frontmatter(d / "SKILL.md")
            with self.subTest(skill=d.name):
                self.assertEqual(fm.get("name"), d.name)
                self.assertRegex(d.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertTrue(0 < len(fm.get("description", "")) <= 1024)
                self.assertFalse(set(fm) - SPEC - CLAUDE_CODE, "unknown frontmatter field")
                self.assertRegex(fm["metadata"].get("version", ""), r'^"\d+\.\d+"$')
                self.assertRegex(fm["metadata"].get("last-reviewed", ""), r'^"\d{4}-\d{2}-\d{2}"$')
                self.assertLessEqual(len(fm.get("compatibility", "")), 500)
                self.assertLess(len((d / "SKILL.md").read_text().splitlines()), 500)

    def test_only_standard_directories(self):
        for d in skill_dirs():
            extra = {p.name for p in d.iterdir()} - {"SKILL.md", "references", "scripts", "assets"}
            self.assertFalse(extra, "%s ships %s" % (d.name, extra))

    def test_local_links_resolve(self):
        for f in list(SKILLS.rglob("*.md")) + list((REPO / "docs").glob("*.md")) + [
                REPO / "README.md", REPO / "README.vi.md", REPO / "evals" / "README.md"]:
            for target in re.findall(r"\]\(([^)#]+)\)", f.read_text(encoding="utf-8")):
                if not target.startswith(("http", "<")):
                    self.assertTrue((f.parent / target).exists(), "%s -> %s" % (f, target))

    def test_no_personal_paths(self):
        for f in [p for p in REPO.rglob("*") if p.suffix in (".md", ".py", ".json", ".yaml")
                  and ".git" not in p.parts and p.name != "test_contract.py"]:
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"/Users/|/home/[a-z]|C:\\Users")

    def test_scripts_parse_and_are_installed(self):
        installed = {name for _, name in rs_init.BIN_FILES}
        for f in SKILLS.glob("*/scripts/*.py"):
            ast.parse(f.read_text(encoding="utf-8"), str(f))
            if f.name != "rs_init.py":  # the installer itself runs from the plugin
                self.assertIn(f.name, installed, "%s is not copied to .rs/bin" % f.name)

    def test_every_known_pack_exists(self):
        for skill, names in (("rs-sensor", rslib.KNOWN_SENSORS), ("rs-method", rslib.KNOWN_METHODS)):
            packs = {p.stem for p in (SKILLS / skill / "references").glob("[a-z]*.md")}
            self.assertEqual(packs, set(names))
            index = (SKILLS / skill / "SKILL.md").read_text()
            for n in names:
                self.assertIn("references/%s.md" % n, index)
                self.assertIn("## Review status", (SKILLS / skill / "references" / (n + ".md")).read_text())


class Examples(unittest.TestCase):
    def test_json_examples_parse(self):
        n = 0
        for f in SKILLS.rglob("*.md"):
            for block in re.findall(r"```json\n(.*?)```", f.read_text(encoding="utf-8"), re.S):
                with self.subTest(file=str(f.relative_to(REPO))):
                    json.loads(block)
                n += 1
        self.assertGreater(n, 5)

    def test_accuracy_example_runs(self):
        text = (SKILLS / "rs-valid" / "references" / "map-accuracy.md").read_text()
        rows = [r.split(",") for r in re.search(r"```csv\n(.*?)```", text, re.S).group(1).strip().splitlines()]
        n = [[int(c) for c in r[1:-1]] for r in rows[1:]]
        result = rs_accuracy.estimate(n, [float(r[-1]) for r in rows[1:]])
        self.assertEqual(round(result["classes"][0]["area"]), 21158)  # ha, as in Olofsson et al. 2014


class Repo(unittest.TestCase):
    def test_json_files_parse(self):
        for f in list((REPO / "evals").glob("*.json")) + list((REPO / ".claude-plugin").glob("*.json")) + [
                REPO / "hooks" / "hooks.json"]:
            json.loads(f.read_text(encoding="utf-8"))

    def test_versions_agree(self):
        plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text())["version"]
        market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())["plugins"][0]["version"]
        changelog = re.search(r"^## (\d+\.\d+\.\d+)", (REPO / "CHANGELOG.md").read_text(), re.M).group(1)
        readme = re.search(r"\(v(\d+\.\d+\.\d+)\)", (REPO / "README.md").read_text(encoding="utf-8")).group(1)
        cff = re.search(r"^version: \"?([\d.]+)", (REPO / "CITATION.cff").read_text(), re.M).group(1)
        self.assertEqual({plugin}, {market, changelog, readme, cff})

    def test_eval_cases_are_well_formed(self):
        skills = {d.name for d in skill_dirs()}
        for f in (REPO / "evals").glob("*.json"):
            for case in json.loads(f.read_text(encoding="utf-8"))["cases"]:
                self.assertIn(case["skill"], skills)
                self.assertTrue(case["prompt"] and case["expect"] and case["state"])


if __name__ == "__main__":
    unittest.main()
