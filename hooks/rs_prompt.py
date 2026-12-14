#!/usr/bin/env python3
"""UserPromptSubmit hook: record the user's decision inside an rs project
(python .rs/bin/rs_state.py permit ...) when they either

- type /rs-lock plan|amend|test [arg], or
- answer a plain yes ("ok", "đồng ý", "yes, lock it") to the request the agent just made with
  `rs_state.py ask`. Any other answer cancels that request.

Only the user's own prompt reaches this hook, so the agent cannot grant itself a lock.
Prints nothing for any other prompt."""
import json
import os
import re
import subprocess
import sys
import time
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from session_start import find_root  # noqa: E402

LOCK = re.compile(r"^\s*/(?:[\w.-]+:)?rs-lock\b[ \t]*(\S*)[ \t]*(.*)$", re.S)
REQUEST_TTL_S = 30 * 60
# A yes is a short message made only of these words, with at least one that means yes, so that
# "ok but change the metric first" or "khóa luận..." never count.
FILLER = set("it the please plan test now đi luôn nhé nha ạ rồi em anh chị mình kế hoạch".split())
YES = set("yes y yep yeah yup ok okay oke okie sure confirm confirmed go ahead lock open "
          "đồng ý ừ ừm ờ vâng dạ được đc chốt xác nhận khóa khoá mở".split())


def is_yes(text):
    words = re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())
    return 0 < len(words) <= 10 and set(words) <= YES | FILLER and bool(set(words) & YES)


def permit(root, action, arg):
    try:
        r = subprocess.run([sys.executable, os.path.join(root, ".rs", "bin", "rs_state.py"),
                            "permit", action, arg], cwd=root, capture_output=True, text=True,
                           timeout=15)
        return (r.stdout or r.stderr).strip()
    except Exception as e:  # never block the user's prompt
        return "(could not record the permit: %s)" % e


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    prompt = data.get("prompt") or ""
    root = find_root(data.get("cwd") or os.getcwd())
    if not root:
        return 0
    req_path = os.path.join(root, ".rs", "permit_request.json")
    req = None
    try:  # a request is answered by the very next prompt, whatever it says
        with open(req_path, encoding="utf-8") as f:
            req = json.load(f)
        os.remove(req_path)
    except (OSError, ValueError):
        pass
    m = LOCK.match(prompt)
    if m:
        action, arg = m.group(1).lower(), m.group(2).strip()
        if action not in ("plan", "amend", "test"):
            print("/rs-lock needs one of: plan, amend, test. No permit was recorded.")
        else:
            print(permit(root, action, arg))
        return 0
    if not req or time.time() - float(req.get("ts") or 0) > REQUEST_TTL_S:
        return 0
    if is_yes(prompt):
        print("The user confirmed the request (%s %s). %s Carry out the step now (rs-lock)." % (
            req.get("action"), req.get("arg") or "", permit(root, req.get("action"), req.get("arg") or "")))
    else:
        print("The pending request (%s) was cancelled: the user did not answer yes. Ask again when "
              "it is settled." % req.get("action"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
