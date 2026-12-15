#!/usr/bin/env python3
"""Read and change project state (.rs/state.yaml). The only way state changes.

Usage:
  python .rs/bin/rs_state.py show
  python .rs/bin/rs_state.py set-stage <research|setup|plan|data|exp|write>
  python .rs/bin/rs_state.py lock-protocol
  python .rs/bin/rs_state.py unlock-protocol --reason "why the locked plan must change"
  python .rs/bin/rs_state.py open-test --run NNN [--approved-by "Name"]
  python .rs/bin/rs_state.py ask plan | amend "<reason>" | test NNN
  python .rs/bin/rs_state.py permit plan|amend|test [ARG] [--quote "<the user's words>"]

lock-protocol, unlock-protocol and open-test are the user's decisions: they need a permit that
records how the user confirmed. The agent runs `ask` and puts the question to the user. Their
plain yes (or their typing /rs-lock plan|amend|test) becomes the permit:
  - where the harness runs this plugin's UserPromptSubmit hook, the hook writes it;
  - elsewhere the agent runs `permit ACTION --quote "<their exact words>"`; the quote must be a
    yes to a pending request for ACTION, or /rs-lock ACTION, and goes to the journal;
  - the user can always run `permit ACTION` in their own terminal.
Where the guard hook runs, it stops the agent from running `permit` at all.

Moving the stage forward runs rs_check for the new stage first.
Every lock, unlock and test opening is written to the journal.
"""
import argparse
import sys
import time
from pathlib import Path

_here = Path(__file__).resolve().parent
sys.path.insert(0, str(_here))
if not (_here / "rslib.py").exists():
    sys.path.insert(0, str(_here.parents[1] / "rs-setup" / "scripts"))
import rslib  # noqa: E402
import rs_check  # noqa: E402

STAGE_CHECK = {"data": "data", "exp": "exp", "write": "write"}


def print_findings(F):
    for l, m, f in F.items:
        if l != "ok":
            print("  [%s] %s%s" % (l, m, ("  → %s" % f) if f else ""))


def cmd_show(root, a):
    state = rslib.load_state(root)
    for k, v in state.items():
        print("%-20s %s" % (k + ":", rslib.fmt(v)))
    return 0


def cmd_set_stage(root, a):
    state = rslib.load_state(root)
    cur = state.get("stage", "setup")
    new = a.stage
    if rslib.STAGES.index(new) > rslib.STAGES.index(cur) and new in STAGE_CHECK:
        F = rs_check.run_checks(root, STAGE_CHECK[new])
        if F.blocked:
            print("cannot move to stage '%s'; missing:" % new)
            print_findings(F)
            return 1
    rslib.update_state(root, stage=new)
    rslib.append_journal(root, "note", "Stage changed: %s → %s." % (cur, new))
    print("stage: %s → %s" % (cur, new))
    return 0


def cmd_permit(root, a):
    quote, arg, via = (a.quote or "").strip(), a.arg, "terminal"
    if quote and a.via == "hook":
        via = "hook"  # the hook has already matched the user's own prompt
    elif quote:
        via = "agent"
        typed = rslib.LOCK_RE.match(quote)
        req = rslib.read_json(rslib.request_path(root), None) or {}
        pending = req.get("action") == a.action and \
            time.time() - float(req.get("ts") or 0) < rslib.PERMIT_TTL_S
        try:  # the user's answer settles the request either way, as with the hook
            rslib.request_path(root).unlink()
        except OSError:
            pass
        if typed and typed.group(1).lower() == a.action:
            arg = arg or typed.group(2).strip()
        elif pending and rslib.is_yes(quote):
            arg = arg or req.get("arg", "")
        else:
            raise rslib.RSError(
                "%r is not the user's plain yes to a pending request for '%s' (rs_state.py ask %s), "
                "nor /rs-lock %s; the request is cancelled. When the question is settled, ask again "
                "and quote their answer exactly." % (quote, a.action, a.action, a.action))
    rslib.write_permit(root, a.action, arg, quote, via)
    print("permit recorded: %s%s, confirmed by %s (valid %d minutes)" % (
        a.action, (" " + arg) if arg else "", rslib.confirmed_by({"quote": quote, "via": via}),
        rslib.PERMIT_TTL_S // 60))
    return 0


def lock_ready(root):
    """Raise unless the protocol can be locked; return its plan codes."""
    if not rslib.protocol_path(root).exists():
        raise rslib.RSError("docs/protocol.md does not exist; write it first (rs-plan)")
    codes = rslib.protocol_codes(root)
    if not codes:
        raise rslib.RSError("docs/protocol.md has no plan codes (H1, B1, A1, ...)")
    unset = rslib.unset_keys(rslib.load_config(root), rslib.PLAN_CONFIG_KEYS)
    if unset:  # the protocol's required content depends on these
        raise rslib.RSError("set %s in .rs/config.yaml before locking the protocol" % ", ".join(unset))
    if not (rslib.load_config(root).get("track") or {}).get("primary_metric"):
        raise rslib.RSError("set track.primary_metric in .rs/config.yaml before locking the protocol: "
                            "the metric that decides (rs-plan); setting it later is an amendment")
    return codes


def cmd_ask(root, a):
    """Record what the agent is about to ask; the user's yes turns it into a permit."""
    arg = (a.arg or "").strip()
    if a.action == "plan":
        lock_ready(root)
        what = "lock the plan (docs/protocol.md) and the primary metric"
    elif a.action == "amend":
        if len(arg) < 10:
            raise rslib.RSError("give the reason for the amendment, in the user's words")
        what = "amend the locked plan: %s" % arg
    else:
        if not arg:
            raise rslib.RSError("name the run the test set opens for: ask test NNN")
        F = rs_check.run_checks(root, "test", arg)
        if F.blocked:
            print("cannot ask yet; missing:")
            print_findings(F)
            return 1
        what = "open the test set once, for run %s" % rslib.resolve_run(root, arg).name
    rslib.write_request(root, a.action, arg)
    print("request recorded: %s." % what)
    print("Now ask the user in one message what this fixes, and that a plain yes confirms it. "
          "Their next message decides: anything but a yes cancels it. After a yes, run the step; if "
          "it says there is no permit (no hook here), run rs_state.py permit %s --quote "
          "\"<their exact words>\" first." % a.action)
    return 0


def cmd_lock(root, a):
    p = rslib.protocol_path(root)
    codes = lock_ready(root)
    state = rslib.load_state(root)
    digest = rslib.sha256_file(p)
    track = rslib.track_digest(root)
    if state.get("protocol_locked") and state.get("protocol_sha256") == digest and \
            state.get("track_sha256") in (None, track):
        print("protocol already locked and unchanged")
        return 0
    if state.get("protocol_locked"):
        raise rslib.RSError("protocol is locked but the file or the track settings changed. Run "
                            "unlock-protocol --reason first so the change is recorded, then lock again")
    permit = rslib.check_permit(root, ["plan", "amend"])
    upd = dict(protocol_locked=True, protocol_sha256=digest, track_sha256=track,
               protocol_locked_at=rslib.now_iso())
    stage = state.get("stage", "setup")
    if rslib.STAGES.index(stage) < rslib.STAGES.index("data"):
        upd["stage"] = "data"
    rslib.update_state(root, **upd)
    rslib.append_journal(root, "protocol", "Protocol locked (sha256 %s…). Codes: %s. Confirmed by %s." % (
        digest[:12], ", ".join(codes), rslib.confirmed_by(permit)))
    rslib.drop_permit(root)
    print("protocol locked (sha256 %s…); codes: %s" % (digest[:12], ", ".join(codes)))
    if "stage" in upd:
        print("stage: %s → data" % stage)
    return 0


def cmd_unlock(root, a):
    reason = (a.reason or "").strip()
    if len(reason) < 10:
        raise rslib.RSError("--reason is required (at least a full sentence)")
    state = rslib.load_state(root)
    if not state.get("protocol_locked"):
        print("protocol is not locked")
        return 0
    permit = rslib.check_permit(root, ["amend"])
    did = rslib.append_journal(root, "decision", "Protocol unlocked for amendment "
                               "(was sha256 %s…). Reason: %s Confirmed by %s." % (
                                   str(state.get("protocol_sha256"))[:12], reason,
                                   rslib.confirmed_by(permit)),
                               refs=["protocol"])
    rslib.update_state(root, protocol_locked=False)
    print("protocol unlocked (%s). Edit docs/protocol.md, then run lock-protocol." % did)
    return 0


def cmd_open_test(root, a):
    permit = rslib.check_permit(root, ["test"])
    who = (a.approved_by or "").strip() or rslib.confirmed_by(permit)
    want = permit.get("arg", "").split()[:1]
    if want and rslib.run_num(want[0]) != rslib.run_num(rslib.resolve_run(root, a.run).name):
        raise rslib.RSError("the user approved the test set for run %s, not %s" % (want[0], a.run))
    F = rs_check.run_checks(root, "test", a.run)
    if F.blocked:
        print("cannot open the test set; missing:")
        print_findings(F)
        return 1
    d = rslib.resolve_run(root, a.run)
    rid = "%03d" % rslib.run_num(d.name)
    rslib.update_state(root, test_opened=True, test_opened_at=rslib.now_iso(),
                       test_opened_run=d.name, test_approved_by=who)
    rslib.drop_permit(root)
    rslib.append_journal(root, "test", "Test set opened for run %s, approved by %s. "
                         "This is the only test evaluation." % (d.name, who), refs=[rid])
    print("test set opened for %s (approved by %s)." % (d.name, who))
    print("Evaluate this run on the test split once and write "
          "experiments/%s/test_metrics.json with \"split\": \"test\"." % d.name)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("set-stage")
    s.add_argument("stage", choices=rslib.STAGES)
    sub.add_parser("lock-protocol")
    s = sub.add_parser("unlock-protocol")
    s.add_argument("--reason", required=True)
    s = sub.add_parser("open-test")
    s.add_argument("--run", required=True)
    s.add_argument("--approved-by")
    s = sub.add_parser("ask", help="record a request the user confirms with a plain yes")
    s.add_argument("action", choices=rslib.PERMIT_ACTIONS)
    s.add_argument("arg", nargs="?", default="")
    s = sub.add_parser("permit", help="record the user's confirmation (see the usage above)")
    s.add_argument("action", choices=rslib.PERMIT_ACTIONS)
    s.add_argument("arg", nargs="?", default="")
    s.add_argument("--quote", help="the user's exact words confirming it")
    s.add_argument("--via", choices=["hook"], help=argparse.SUPPRESS)
    a = ap.parse_args()
    root = rslib.find_root(a.root)
    return {"show": cmd_show, "set-stage": cmd_set_stage, "lock-protocol": cmd_lock,
            "unlock-protocol": cmd_unlock, "open-test": cmd_open_test, "permit": cmd_permit,
            "ask": cmd_ask}[a.cmd](root, a)


if __name__ == "__main__":
    rslib.cli(main)
