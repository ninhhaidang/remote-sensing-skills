---
name: rs-research
description: Turn a remote sensing research idea into options — clarify the idea, search literature, datasets and methods, and write cited notes plus 2–3 candidate approaches to docs/research/. Use when the user has an idea and needs related work, data sources or candidate methods, before or after the project is set up.
compatibility: Web search and fetch tools for the literature search; rs_cite.py needs Python 3.8+ and network access to api.crossref.org.
metadata:
  version: "1.3"
  last-reviewed: "2026-12-15"
---

# rs-research: from idea to options

Produces `docs/research/` notes that rs-setup and rs-plan read. Works in any folder: `.rs/`
does not need to exist yet. Create `docs/research/` if it is missing.

The one hard rule: **cite only what you opened and read in this session.** A source you remember but
did not open is listed as a lead, not a citation.

## Steps

1. **Pin down the idea.** Read what `docs/research/` already holds and what the user said. Work
   out: the phenomenon and the quantity to be mapped or measured; region and period; what data the
   user has or can get; what would count as a result; deadline and venue if any. Ask one short
   question only for what changes the search and cannot be inferred (usually the region or the
   quantity); for the rest, state your assumption at the top of the notes and go on.

2. **Read the packs.** For each data type and method family in play, read the matching file in the
   rs-sensor and rs-method skills (`references/<pack>.md`). They give the usual products,
   baselines and pitfalls, so the search starts from the right terms.

3. **Search.** Use the web search and fetch tools available in the session. If there are none, say
   so and work only from papers and links the user provides. Cover three things:
   - **Literature**: recent reviews first, then the closest 5–10 papers. For each: what data, what
     method, what validation design, what number, what they say is unsolved.
   - **Data**: imagery archives and cloud catalogues, public benchmarks, reference data (field
     networks, existing maps). For each: coverage in space and time, resolution, licence, access
     route, known problems.
   - **Methods and code**: open implementations, pretrained weights, the baseline a reviewer will
     expect.

4. **Write the notes**, one file per topic (`docs/research/<topic>.md`, lower-case with hyphens),
   following [assets/note.md](assets/note.md). Every claim taken from a source carries its key,
   e.g. `[Olofsson2014]`. Mark each source with how much was read: `full text`, `abstract only`,
   `documentation page`. Numbers are copied with their context (dataset, split, metric).
   Your own reasoning is marked "inferred".

5. **Verify the references.** Give every source its DOI in the Sources table when it has one,
   then run `python <base>/scripts/rs_cite.py docs/research/*.md` (`<base>` is this skill's
   directory; in a project, `python .rs/bin/rs_cite.py`). It looks each reference up in CrossRef:
   - `verified`: title and year match the record.
   - `mismatch`: fix the reference from the record, or drop it if it is a different work.
   - `not_found`: books, proceedings, datasets and preprints are often absent; open the source
     and confirm by hand, and say so in the "Read" column.
   - `error`: the lookup itself failed (no network, CrossRef down); it says nothing about the
     reference. Re-run later, or confirm by hand.
   A reference that cannot be confirmed either way moves to "Not read". The check proves the
   work exists and is cited correctly; it does not prove that the note's claim is in it.

6. **Write `docs/research/options.md`**: 2–3 candidate approaches, each with data, method,
   validation idea (how calibration and validation stay independent — see rs-valid), main risks,
   rough cost (data volume, compute hours, labelling effort) and what would make it fail. End with
   a recommendation and a suggested project profile for rs-setup:

   ```yaml
   sensors: [sar, multispectral]
   methods: [deep-learning]
   task: segmentation
   goal: application
   data_mode: self-prepared
   temporal: series
   has_learning: true
   ```

7. **Hand over.** Tell the user the options in a few lines, what is still unknown, and the next
   step in plain words: setting up the project (rs-setup) if there is no `.rs/`, otherwise
   planning the study (rs-plan); the user just says yes. In a project with `.rs/`, record
   the outcome: `python .rs/bin/rs_journal.py add --kind note --text "Research notes: ..."`.

## Rules

- Do not present an unverified dataset property (resolution, licence, coverage) as fact. Open the
  provider's page, or write "not checked".
- A paper's reported accuracy is its own number under its own validation design. Say what the
  design was; random-pixel splits inflate numbers (rs-valid).
- Stop and ask before downloading data. Acquisition belongs to rs-data.
- Leads that were not opened go in a "Not read" list at the end of the note, without claims.
- A number or finding is attributed to a source only if you read it there (the full text, or the
  abstract itself on the publisher's or index page). A search snippet, a summary or metadata is
  not reading: such a source goes in "Not read", and its numbers are not used.
- Rank sources by reliability: provider documentation and publisher pages first, indexed
  metadata (CrossRef, arXiv) second, search-engine summaries and blogs last and never as the only
  support for a fact about a dataset.
