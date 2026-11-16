---
name: rs-log
description: Write to the append-only research journal of an rs project — notes, questions, answers, decisions, dead ends, lessons — and write the periodic summary after every 5–10 finished runs. Use when the user wants to note, record, log or summarise something, when a decision or dead end happens during other work, or when a script says a journal summary is due.
argument-hint: "[note text | summary]"
compatibility: Needs a project created by /rs-setup (.rs/) and Python 3.8+; scripts use the standard library only.
metadata:
  version: "1.1"
  last-reviewed: "2026-11-16"
---

# rs-log: research journal

The journal answers *why* something was tried and *what was learned*; the ledger answers *what
changed and what happened*. Do not copy ledger tables into the journal; reference run ids.

Files: `journal/YYYY-MM-DD.md` (one per day, append-only) and `journal/INDEX.md` (generated: open and
answered questions, decisions, dead ends, lessons, summaries). Only the script writes them:

```
python .rs/bin/rs_journal.py add --kind <kind> --text "..." [--ref 007,Q2]
```

Use `--text -` and pipe the text for multi-line entries. Never edit or delete an entry; the guard
blocks direct writes. To correct something, add a new entry that references the old one.

## Kinds

| Kind | Id | Write when | Content |
|---|---|---|---|
| `note` | — | an observation worth keeping | what you saw, where (run id, file, figure) |
| `question` | Q# | something is unclear and matters later | the question and why it matters |
| `answer` | — | a question is resolved; `--ref Q#` required | the answer and its evidence |
| `decision` | D# | a choice changes what will be done | the choice, the alternatives, the reason, run ids |
| `deadend` | X# | an idea is ruled out | what was tried, the evidence (run ids, verdicts), so nobody retries it |
| `lesson` | L# | something reusable beyond this run | the rule, and the case that taught it |
| `summary` | S# | periodic, via the `summary` command | see below |

`run`, `protocol` and `test` entries are written automatically by `rs_run.py` and `rs_state.py`.

## Writing an entry

Short and specific: what was done, what was observed, what was decided, what is next. Refer to
runs by id (`007`) and plan codes (`H2`); put them in `--ref` too so `rs_query.py run 007` finds
the entry. Numbers in an entry must come from script output (copy them). Mark interpretation as
such ("likely because…"). One idea per entry.

When the user dictates a note, write it in their words; add refs, do not embellish.

## Periodic summary

Due after `track.summary_every` finished runs (default 5); `rs_run.py finish` and `rs_status.py`
say when. Write it yourself at a natural pause (a line of runs finished, the session winding
down) without asking, and tell the user in one line that it is there. Never interrupt what the
user is doing for it.

1. `python .rs/bin/rs_journal.py facts` prints the runs since the last summary with Δ and verdicts,
   the current best run, new decisions/dead ends/questions, and open questions.
2. Write the summary from those facts only (5–15 lines):
   - what was tested (codes, parameters) and the verdicts, with numbers copied from the facts;
   - what it means for the hypotheses in `docs/protocol.md` (say "supported", "not supported",
     "inconclusive (within noise)");
   - dead ends to record (add them as `deadend` entries too) and open questions;
   - the proposed next 1–3 runs and why.
3. Record it, then show the user its first lines:
   `python .rs/bin/rs_journal.py summary --text -` (stdin). This resets the counter.

## Other commands

`show [--last N] [--kind K] [--ref R] [--grep T] [--since DATE]` · `due` · `index` (rebuild INDEX.md).
