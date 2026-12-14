"""Shared helpers for remote-sensing-skills project scripts.

Standard library only (Python 3.8+). PyYAML is used for config files when it
is installed; otherwise a small built-in parser handles the subset of YAML
these projects use (maps, lists, inline [a, b] / {k: v}, scalars, comments).

This file is copied into <project>/.rs/bin/ by rs_init.py together with the
other rs_*.py scripts. Do not edit the copy in a project; edit the plugin.
"""
import datetime
import hashlib
import json
import math
import os
import re
import subprocess
import time
import unicodedata
from pathlib import Path

VERSION = "0.8.0"  # the plugin version; tests keep it equal to .claude-plugin/plugin.json
RS_DIR = ".rs"

STAGES = ["research", "setup", "plan", "data", "exp", "write"]
ENUMS = {
    "goal": ["method", "application", "data-product"],
    "data_mode": ["self-prepared", "public-benchmark", "cloud"],
    "temporal": ["single", "bi", "series"],
    "task": ["classification", "segmentation", "detection", "change", "regression",
             "deformation", "restoration", "retrieval", "other"],
}
# setup asks only what is known on day one; the rest must be settled before the protocol is locked
SETUP_CONFIG_KEYS = ["name", "sensors", "task"]
PLAN_CONFIG_KEYS = ["methods", "goal", "data_mode", "temporal", "has_learning"]
REQUIRED_CONFIG_KEYS = SETUP_CONFIG_KEYS + PLAN_CONFIG_KEYS


def unset_keys(cfg, keys):
    return [k for k in keys if cfg.get(k) in (None, "", [])]


def profile_is(cfg, key, *values):
    """True when a profile field equals one of `values`, or is a list holding one of them
    (e.g. data_mode: [cloud, self-prepared])."""
    v = cfg.get(key)
    return any(x in values for x in (v if isinstance(v, list) else [v]))


# Decisions that are the user's to take: rs_state.py refuses them without a fresh permit. The permit
# records the user's own words: written by the UserPromptSubmit hook where the harness runs it, by
# the agent quoting the user (`rs_state.py permit ... --quote`) where it does not, or by the user
# in their own terminal.
PERMIT_ACTIONS = ["plan", "amend", "test"]
PERMIT_TTL_S = 30 * 60
LOCK_RE = re.compile(r"^\s*[/$](?:[\w.-]+:)?rs-lock\b[ \t]*(\S*)[ \t]*(.*)$", re.S)
# A yes is a short message made only of these words, with at least one that means yes, so that
# "ok but change the metric first" or "khóa luận..." never count.
_FILLER = set("it the please plan test now đi luôn nhé nha ạ rồi em anh chị mình kế hoạch".split())
_YES = set("yes y yep yeah yup ok okay oke okie sure confirm confirmed go ahead lock open "
           "đồng ý ừ ừm ờ vâng dạ được đc chốt xác nhận khóa khoá mở".split())


def is_yes(text):
    words = re.findall(r"\w+", unicodedata.normalize("NFC", text or "").lower())
    return 0 < len(words) <= 10 and set(words) <= _YES | _FILLER and bool(set(words) & _YES)
KNOWN_SENSORS = ["sar", "multispectral", "hyperspectral", "thermal", "lidar", "uav",
                 "dem", "passive-microwave", "altimetry", "atmosphere"]
KNOWN_METHODS = ["deep-learning", "foundation-model", "classical-ml", "index-threshold",
                 "physical-model", "time-series", "change-detection", "object-detection",
                 "insar", "restoration"]

RUN_KINDS = ["baseline", "single", "sweep", "bundle", "repeat", "probe", "process"]
# kinds that need no plan and never enter comparisons; process runs produce data or products, not metrics
FREE_KINDS = ("probe", "process")
RUN_STATUSES = ["planned", "running", "done", "failed", "aborted"]

JOURNAL_KINDS = ["note", "run", "question", "answer", "decision", "deadend", "lesson",
                 "summary", "protocol", "test"]
JOURNAL_PREFIX = {"question": "Q", "decision": "D", "deadend": "X", "lesson": "L",
                  "summary": "S"}
JOURNAL_HEADER = re.compile(
    r"^### (\d{2}:\d{2}) · ([a-z]+)(?: ([QDXLS]\d+))?(?: · ref (.+?))?\s*$")


class RSError(Exception):
    """A user-facing error: printed without a traceback."""


# --------------------------------------------------------------------- basics

def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def permit_path(root):
    return Path(root) / RS_DIR / "permit.json"


def request_path(root):
    return Path(root) / RS_DIR / "permit_request.json"


def write_request(root, action, arg=""):
    """The agent asks; the user's next prompt confirms (hooks/rs_prompt.py) or cancels it."""
    if action not in PERMIT_ACTIONS:
        raise RSError("action must be one of: %s" % ", ".join(PERMIT_ACTIONS))
    write_json(request_path(root), {"action": action, "arg": (arg or "").strip()[:500],
                                    "at": now_iso(), "ts": time.time()})


def write_permit(root, action, arg="", quote=None, via="terminal"):
    if action not in PERMIT_ACTIONS:
        raise RSError("permit action must be one of: %s" % ", ".join(PERMIT_ACTIONS))
    write_json(permit_path(root), {"action": action, "arg": (arg or "").strip()[:500],
                                   "quote": (quote or "").strip()[:300] or None, "via": via,
                                   "at": now_iso(), "ts": time.time()})


def confirmed_by(permit):
    """How the user confirmed, for the journal."""
    quote = permit.get("quote")
    via = {"hook": "recorded by the hook", "agent": "quoted by the agent"}.get(
        permit.get("via"), "in the user's own terminal")
    return ("the user: \u00ab%s\u00bb (%s)" % (quote, via)) if quote else "the user (%s)" % via


def check_permit(root, actions):
    """Return the user's permit for one of `actions`, or raise. Does not consume it."""
    p = read_json(permit_path(root), None) or {}
    fresh = time.time() - float(p.get("ts") or 0) < PERMIT_TTL_S
    if p.get("action") not in actions or not fresh:
        raise RSError("no permit: this is the user's decision. If you have not asked yet, run "
                      "rs_state.py ask %s and ask them. If they already answered yes and no hook "
                      "recorded it, run rs_state.py permit %s --quote \"<their exact words>\". "
                      "Never confirm it for them." % (actions[0], actions[0]))
    return p


def drop_permit(root):
    try:
        permit_path(root).unlink()
    except OSError:
        pass


def today():
    return datetime.date.today().isoformat()


def find_root(start=None):
    p = Path(start or os.getcwd()).resolve()
    for q in [p] + list(p.parents):
        if (q / RS_DIR / "state.yaml").is_file():
            return q
    raise RSError("Not inside an rs project (no .rs/state.yaml found above %s). "
                  "Set the project up first (rs-setup)." % p)


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, sort_keys=False)
        f.write("\n")
    os.replace(tmp, path)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not (
        isinstance(v, float) and math.isnan(v))


def fmt(v, nd=4):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        if v != 0 and (abs(v) < 1e-3 or abs(v) >= 1e5):
            return "%.3g" % v
        return ("%." + str(nd) + "f") % v
    if isinstance(v, (list, dict)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def fmt_val(v):
    """Format a config value compactly (no padding of floats)."""
    if isinstance(v, float):
        return "%.6g" % v
    return fmt(v)


def git_info(root):
    def run(*args):
        return subprocess.run(["git"] + list(args), cwd=root, capture_output=True,
                              text=True, timeout=10)
    try:
        head = run("rev-parse", "HEAD")
        if head.returncode != 0:
            return {"commit": None, "dirty": None}
        dirty = run("status", "--porcelain", "--untracked-files=no")
        return {"commit": head.stdout.strip(), "dirty": bool(dirty.stdout.strip())}
    except Exception:
        return {"commit": None, "dirty": None}


# ------------------------------------------------------------------ YAML-lite

def _strip_comment(s):
    out, q = [], None
    for i, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _split_top(s):
    parts, depth, q, cur = [], 0, None, []
    for ch in s:
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
            continue
        cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur))
    return [p.strip() for p in parts]


def parse_scalar(s):
    """Parse one YAML scalar or inline collection."""
    s = s.strip()
    if s == "":
        return None
    if len(s) >= 2 and s[0] in "\"'" and s[-1] == s[0]:
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        return [parse_scalar(x) for x in _split_top(inner)] if inner else []
    if s.startswith("{") and s.endswith("}"):
        inner = s[1:-1].strip()
        d = {}
        for part in (_split_top(inner) if inner else []):
            k, _, v = part.partition(":")
            d[k.strip().strip("\"'")] = parse_scalar(v)
        return d
    low = s.lower()
    if low in ("null", "~"):
        return None
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s


def _yaml_lines(text):
    out = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#") or raw.strip() == "---":
            continue
        c = _strip_comment(raw.replace("\t", "    "))
        if c.strip():
            out.append((len(c) - len(c.lstrip(" ")), c.strip()))
    return out


def _is_item(c):
    return c == "-" or c.startswith("- ")


def _parse_block(lines, i, indent):
    if _is_item(lines[i][1]):
        return _parse_list(lines, i, indent)
    return _parse_map(lines, i, indent)


def _parse_value(lines, i, indent, rest):
    """Value after 'key:' or '-'. i points to the next line."""
    if rest == "":
        if i < len(lines) and (lines[i][0] > indent or
                               (lines[i][0] == indent and _is_item(lines[i][1]))):
            return _parse_block(lines, i, lines[i][0])
        return None, i
    if rest in ("|", ">", "|-", ">-", "|+", ">+"):
        parts = []
        while i < len(lines) and lines[i][0] > indent:
            parts.append(lines[i][1])
            i += 1
        return ("\n" if rest.startswith("|") else " ").join(parts), i
    return parse_scalar(rest), i


def _parse_map(lines, i, indent):
    d = {}
    while i < len(lines):
        ind, c = lines[i]
        if ind < indent or (ind == indent and _is_item(c)):
            break
        if ind > indent:
            raise RSError("YAML: unexpected indentation near '%s'" % c)
        key, sep, rest = c.partition(":")
        if not sep:
            raise RSError("YAML: expected 'key: value' near '%s'" % c)
        val, i = _parse_value(lines, i + 1, indent, rest.strip())
        d[key.strip().strip("\"'")] = val
    return d, i


def _parse_list(lines, i, indent):
    out = []
    while i < len(lines):
        ind, c = lines[i]
        if ind != indent or not _is_item(c):
            break
        rest = c[1:].strip()
        if rest and re.match(r"^[^\s\"'\[{][^:]*:(\s|$)", rest):
            sub = indent + (len(c) - len(c[1:].lstrip()))
            lines[i] = (sub, rest)
            val, i = _parse_map(lines, i, sub)
        else:
            val, i = _parse_value(lines, i + 1, indent, rest)
        out.append(val)
    return out, i


def load_yaml_text(text, use_pyyaml=True):
    if use_pyyaml:
        try:
            import yaml  # type: ignore
            return yaml.safe_load(text) or {}
        except ImportError:
            pass
    lines = _yaml_lines(text)
    if not lines:
        return {}
    val, i = _parse_block(lines, 0, lines[0][0])
    if i < len(lines):
        raise RSError("YAML: could not parse near '%s'" % lines[i][1])
    return val


def load_yaml(path, use_pyyaml=True):
    with open(path, encoding="utf-8") as f:
        return load_yaml_text(f.read(), use_pyyaml)


def get_dotted(d, dotted, default=None):
    cur = d
    for k in dotted.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


def set_yaml_value(text, dotted, new_raw):
    """Replace the scalar value of a dotted key in YAML text, keeping comments
    and layout. Returns (new_text, old_value). Keys inside lists are not
    supported. Raises RSError if the key is missing or is a block."""
    keys = dotted.split(".")
    lines = text.splitlines(True)
    stack = []
    key_re = re.compile(r"^(\s*)([^\s:#\-\"'][^:#]*?|\"[^\"]+\"|'[^']+')\s*:(\s+|$)(.*)$")
    for idx, raw in enumerate(lines):
        s = raw.rstrip("\r\n")
        st = s.strip()
        if not st or st.startswith("#") or st.startswith("-"):
            continue
        m = key_re.match(s)
        if not m:
            continue
        ind = len(m.group(1))
        key = m.group(2).strip().strip("\"'")
        while stack and stack[-1][0] >= ind:
            stack.pop()
        path = [k for _, k in stack] + [key]
        if path == keys:
            rest = m.group(4)
            val_part = _strip_comment(rest)
            comment = rest[len(val_part):].strip() if rest.strip() != val_part.strip() else ""
            if val_part.strip() == "" or val_part.strip() in ("|", ">", "|-", ">-"):
                nxt = [l for l in lines[idx + 1:] if l.strip() and not l.lstrip().startswith("#")]
                if nxt and (len(nxt[0]) - len(nxt[0].lstrip(" "))) > ind:
                    raise RSError("'%s' is a block, not a single value; change one of its "
                                  "children instead" % dotted)
            old = parse_scalar(val_part)
            line = "%s%s: %s" % (m.group(1), m.group(2), new_raw)
            if comment:
                line += "  " + comment
            lines[idx] = line + ("\n" if raw.endswith("\n") else "")
            return "".join(lines), old
        stack.append((ind, key))
    raise RSError("key '%s' not found in config" % dotted)


def add_yaml_key(text, dotted, new_raw):
    """Add a key that is not in the YAML text yet, under its deepest existing parent block.
    Returns the new text. Raises RSError if the key exists or a parent holds a value."""
    keys = dotted.split(".")
    if get_dotted(load_yaml_text(text), dotted, KeyError) is not KeyError:
        raise RSError("key '%s' already exists; change it without '+'" % dotted)
    lines = text.splitlines(True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    key_re = re.compile(r"^(\s*)([^\s:#\-\"'][^:#]*?)\s*:(\s+|$)(.*)$")
    stack, at, ind, depth = [], len(lines), 0, 0  # insert at end of file, top level, by default
    for idx, raw in enumerate(lines):
        st = raw.strip()
        if not st or st.startswith("#") or st.startswith("-"):
            continue
        m = key_re.match(raw.rstrip("\r\n"))
        if not m:
            continue
        i = len(m.group(1))
        while stack and stack[-1][0] >= i:
            stack.pop()
        stack.append((i, m.group(2).strip()))
        path = [k for _, k in stack]
        if path == keys[:len(path)] and len(path) > depth:
            if _strip_comment(m.group(4)).strip():
                raise RSError("'%s' holds a value, not a block; cannot add '%s' under it" % (
                    ".".join(path), dotted))
            depth, end = len(path), idx + 1
            while end < len(lines) and (not lines[end].strip() or lines[end].lstrip().startswith("#")
                                        or len(lines[end]) - len(lines[end].lstrip(" ")) > i):
                end += 1
            while end > idx + 1 and not lines[end - 1].strip():
                end -= 1
            kids = [l for l in lines[idx + 1:end] if l.strip() and not l.lstrip().startswith("#")]
            at, ind = end, (len(kids[0]) - len(kids[0].lstrip(" "))) if kids else i + 2
    new = []
    for j, k in enumerate(keys[depth:]):
        last = depth + j == len(keys) - 1
        new.append("%s%s:%s\n" % (" " * (ind + 2 * j), k, (" " + new_raw) if last else ""))
    out = "".join(lines[:at] + new + lines[at:])
    if get_dotted(load_yaml_text(out), dotted, KeyError) is KeyError:
        raise RSError("could not add '%s' to the config" % dotted)  # never write a broken config
    return out


# -------------------------------------------------------------- config/state

def load_config(root):
    p = Path(root) / RS_DIR / "config.yaml"
    if not p.exists():
        raise RSError("Missing .rs/config.yaml. Set the project up first (rs-setup).")
    cfg = load_yaml(p)
    if not isinstance(cfg, dict):
        raise RSError(".rs/config.yaml must be a mapping")
    return cfg


def load_state(root):
    return load_yaml(Path(root) / RS_DIR / "state.yaml", use_pyyaml=False)


def yaml_float(v):
    """Float as text that every YAML reader loads as a number: PyYAML (YAML 1.1) reads
    '3e-4' and '1e-05' as strings because the mantissa has no dot."""
    s = repr(float(v))
    m, e, x = s.partition("e")
    return (m + ".0e" + x) if e and "." not in m else s


def _yaml_scalar_text(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return yaml_float(v)
    if isinstance(v, int):
        return repr(v)
    s = str(v)
    if s == "" or re.search(r"[:#\[\]{},&*!|>'\"%@`]", s) or s.lower() in (
            "null", "true", "false", "yes", "no", "on", "off", "~") or parse_scalar(s) != s:
        return json.dumps(s, ensure_ascii=False)
    return s


def update_state(root, **updates):
    """Set flat keys in .rs/state.yaml, keeping comments. Adds missing keys."""
    p = Path(root) / RS_DIR / "state.yaml"
    text = p.read_text(encoding="utf-8")
    updates["updated"] = now_iso()
    for k, v in updates.items():
        try:
            text, _ = set_yaml_value(text, k, _yaml_scalar_text(v))
        except RSError:
            if not text.endswith("\n"):
                text += "\n"
            text += "%s: %s\n" % (k, _yaml_scalar_text(v))
    p.write_text(text, encoding="utf-8")


# ------------------------------------------------------------------ protocol

def protocol_path(root):
    return Path(root) / "docs" / "protocol.md"


PLAN_CODE_RE = re.compile(
    r"^\s*(?:[-*+]\s+|\d+[.)]\s+|\|\s*)?(?:\*\*|__)?([HBA]\d+)(?:\*\*|__)?\s*(?:[:.|\u2014\u2013-]|$)",
    re.MULTILINE)


def protocol_codes(root):
    """Ordered unique plan codes defined in the protocol.

    A code (H1 hypothesis, B1 baseline, A1 ablation) is defined by a line that
    starts with it, optionally after a list marker, a table pipe or bold:
    "- **H1**: ...", "| B2 | ...", "A1. ...". Mentions inside sentences
    (e.g. Sentinel-2 band "B8") do not define codes. When the protocol has a
    "Plan" heading only that section is read, so a band table elsewhere
    ("| B8 | NIR |") does not define codes either."""
    p = protocol_path(root)
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    m = re.search(r"^(#+)[^\n]*\bplan\b[^\n]*$", text, re.MULTILINE | re.IGNORECASE)
    if m:
        end = re.search(r"^#{1,%d}\s" % len(m.group(1)), text[m.end():], re.MULTILINE)
        text = text[m.end():m.end() + end.start()] if end else text[m.end():]
    seen = []
    for c in PLAN_CODE_RE.findall(text):
        if c not in seen:
            seen.append(c)
    return seen


def track_digest(root):
    """Hash of the config values that decide verdicts. Stored when the protocol is locked, so
    changing the primary metric, its direction or the noise floor afterwards is noticed."""
    track = (load_config(root).get("track") or {})
    keys = {k: track.get(k) for k in ("primary_metric", "higher_is_better", "noise")}
    keys["noise"] = keys["noise"] or {}
    if keys["higher_is_better"] is None:
        keys["higher_is_better"] = True
    return hashlib.sha256(json.dumps(keys, sort_keys=True).encode("utf-8")).hexdigest()


def protocol_status(root, state=None):
    """Return (locked, ok, message)."""
    state = state if state is not None else load_state(root)
    p = protocol_path(root)
    if not state.get("protocol_locked"):
        return False, False, "protocol not locked"
    if not p.exists():
        return True, False, "protocol locked but docs/protocol.md is missing"
    if sha256_file(p) != state.get("protocol_sha256"):
        return True, False, ("docs/protocol.md changed after it was locked. Record why with "
                             "rs_state.py unlock-protocol --reason, then lock again")
    if state.get("track_sha256") and track_digest(root) != state.get("track_sha256"):
        return True, False, ("track.primary_metric, higher_is_better or noise in .rs/config.yaml "
                             "changed after the protocol was locked. Restore them, or record why "
                             "with rs_state.py unlock-protocol --reason, then lock again")
    return True, True, "locked %s" % (state.get("protocol_locked_at") or "")


# ---------------------------------------------------------------------- runs

RUN_DIR_RE = re.compile(r"^(\d{3,})-[A-Za-z0-9._-]+$")


def experiments_dir(root):
    return Path(root) / "experiments"


def run_dirs(root):
    d = experiments_dir(root)
    if not d.exists():
        return []
    out = [p for p in d.iterdir() if p.is_dir() and RUN_DIR_RE.match(p.name)]
    return sorted(out, key=lambda p: int(RUN_DIR_RE.match(p.name).group(1)))


def run_num(ref):
    m = re.match(r"^\s*(\d+)", str(ref))
    if not m:
        raise RSError("not a run id: %r (expected e.g. 7, 007 or 007-name)" % ref)
    return int(m.group(1))


def resolve_run(root, ref):
    n = run_num(ref)
    for p in run_dirs(root):
        if int(RUN_DIR_RE.match(p.name).group(1)) == n:
            return p
    raise RSError("run %03d not found in experiments/" % n)


def summarize_metrics(m):
    """metrics.json -> (split, {name: {mean, std, n}}).

    Accepted shapes:
      {"split": "val", "metrics": {"miou": 0.71}}
      {"split": "val", "seeds": {"0": {"miou": 0.71}, "1": {"miou": 0.72}}}
      {"miou": 0.71, "f1": 0.80}                      (flat)
    """
    if not isinstance(m, dict):
        raise RSError("metrics file must be a JSON object")
    split = m.get("split", "val")
    out = {}
    seeds = m.get("seeds")
    if isinstance(seeds, dict) and seeds:
        names = []
        for s in seeds.values():
            for k, v in (s or {}).items():
                if is_num(v) and k not in names:
                    names.append(k)
        for k in names:
            vals = [s[k] for s in seeds.values() if is_num((s or {}).get(k))]
            mean = sum(vals) / len(vals)
            std = (math.sqrt(sum((x - mean) ** 2 for x in vals) / (len(vals) - 1))
                   if len(vals) >= 2 else None)
            out[k] = {"mean": mean, "std": std, "n": len(vals)}
    else:
        src = m.get("metrics") if isinstance(m.get("metrics"), dict) else m
        for k, v in src.items():
            if is_num(v) and k not in ("compute_hours",):
                out[k] = {"mean": float(v), "std": None, "n": 1}
    return split, out


def load_run(root, d):
    d = Path(d)
    num = int(RUN_DIR_RE.match(d.name).group(1))
    info = read_json(d / "run.json", {}) or {}
    rec = {"id": "%03d" % num, "num": num, "dir": d, "name": d.name, "run": info,
           "status": info.get("status", "planned"), "val": {}, "split": None,
           "test": {}, "metrics_error": None}
    for fname, key in (("metrics.json", "val"), ("test_metrics.json", "test")):
        f = d / fname
        if f.exists():
            try:
                split, summ = summarize_metrics(read_json(f))
                rec[key] = summ
                if key == "val":
                    rec["split"] = split
            except (ValueError, RSError) as e:
                rec["metrics_error"] = "%s: %s" % (fname, e)
    return rec


def load_runs(root):
    return [load_run(root, d) for d in run_dirs(root)]


def change_label(run):
    ch = run.get("changes") or []
    if not ch:
        return ""
    return "; ".join("%s: %s → %s" % (c["param"], "(new)" if c.get("added") else fmt_val(c.get("old")),
                                      fmt_val(c.get("new"))) for c in ch)


# ------------------------------------------------------------------- journal

def journal_dir(root):
    return Path(root) / "journal"


def parse_journal(root):
    entries = []
    jd = journal_dir(root)
    if not jd.exists():
        return entries
    for f in sorted(jd.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md")):
        date = f.stem
        cur = None
        for line in f.read_text(encoding="utf-8").splitlines():
            m = JOURNAL_HEADER.match(line)
            if m:
                if cur:
                    entries.append(cur)
                refs = [r.strip() for r in (m.group(4) or "").split(",") if r.strip()]
                cur = {"date": date, "time": m.group(1), "kind": m.group(2),
                       "id": m.group(3), "refs": refs, "lines": [], "file": f.name}
            elif cur is not None:
                cur["lines"].append(line)
        if cur:
            entries.append(cur)
    for e in entries:
        e["text"] = "\n".join(e.pop("lines")).strip()
    return entries


def _next_journal_id(entries, kind):
    prefix = JOURNAL_PREFIX.get(kind)
    if not prefix:
        return None
    nums = [int(e["id"][1:]) for e in entries if e.get("id") and e["id"][0] == prefix]
    return "%s%d" % (prefix, (max(nums) + 1) if nums else 1)


def append_journal(root, kind, text, refs=None, rebuild=True):
    """Append one entry to journal/<today>.md. Returns the entry id (or None)."""
    if kind not in JOURNAL_KINDS:
        raise RSError("journal kind must be one of: %s" % ", ".join(JOURNAL_KINDS))
    text = (text or "").strip()
    if not text:
        raise RSError("journal text is empty")
    text = "\n".join(("#" + l) if l.startswith("### ") else l for l in text.splitlines())
    refs = [r.strip() for r in (refs or []) if str(r).strip()]
    jd = journal_dir(root)
    jd.mkdir(parents=True, exist_ok=True)
    entry_id = _next_journal_id(parse_journal(root), kind)
    f = jd / ("%s.md" % today())
    header = "### %s · %s" % (datetime.datetime.now().strftime("%H:%M"), kind)
    if entry_id:
        header += " " + entry_id
    if refs:
        header += " · ref " + ", ".join(refs)
    with open(f, "a", encoding="utf-8") as fh:
        if f.stat().st_size == 0:
            fh.write("# %s\n" % today())
        fh.write("\n%s\n\n%s\n" % (header, text))
    if rebuild:
        rebuild_journal_index(root)
    return entry_id


def _first_line(text, n=160):
    line = (text or "").strip().splitlines()[0] if (text or "").strip() else ""
    return line if len(line) <= n else line[: n - 1] + "…"


def rebuild_journal_index(root):
    entries = parse_journal(root)
    answered = {}
    for e in entries:
        if e["kind"] == "answer":
            for r in e["refs"]:
                if re.fullmatch(r"Q\d+", r):
                    answered[r] = e

    def item(e):
        refs = [r for r in e["refs"]]
        ref = (" · ref " + ", ".join(refs)) if refs else ""
        return "- **%s** %s%s — %s ([%s](%s))" % (
            e["id"], e["date"], ref, _first_line(e["text"]), e["date"], e["file"])

    sections = [
        ("Open questions", [item(e) for e in entries
                            if e["kind"] == "question" and e["id"] not in answered]),
        ("Answered questions", ["%s\n  - answered %s: %s" % (
            item(e), answered[e["id"]]["date"], _first_line(answered[e["id"]]["text"]))
            for e in entries if e["kind"] == "question" and e["id"] in answered]),
        ("Decisions", [item(e) for e in entries if e["kind"] == "decision"]),
        ("Dead ends", [item(e) for e in entries if e["kind"] == "deadend"]),
        ("Lessons", [item(e) for e in entries if e["kind"] == "lesson"]),
        ("Summaries", [item(e) for e in entries if e["kind"] == "summary"]),
    ]
    out = ["# Journal index", "",
           "<!-- Generated by .rs/bin/rs_journal.py from journal/*.md. Do not edit. -->", ""]
    for title, items in sections:
        out.append("## %s" % title)
        out.append("")
        out.extend(items or ["_none_"])
        out.append("")
    jd = journal_dir(root)
    jd.mkdir(parents=True, exist_ok=True)
    (jd / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
    return entries


# ----------------------------------------------------------------------- CLI

def cli(main):
    """Run main() and print RSError messages without a traceback."""
    import sys
    try:
        rc = main()
    except RSError as e:
        print("error: %s" % e, file=sys.stderr)
        rc = 1
    sys.exit(rc or 0)


def bin_script(root, name):
    return str(Path(root) / RS_DIR / "bin" / name)
