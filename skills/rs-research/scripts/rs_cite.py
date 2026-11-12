#!/usr/bin/env python3
"""Check the references in Markdown files against CrossRef.

Usage:
  python rs_cite.py FILE.md [FILE.md ...] [--json]

A reference is a list item ("- Author (2014). Title. *Journal* ...") or a table
row that contains a year in brackets or a DOI. With a DOI the record is fetched
directly; without one CrossRef is searched by the reference text.

Status per reference:
  verified    title and year match the CrossRef record
  mismatch    a record was found but title or year differ: read the line
  not_found   nothing close enough: books, proceedings and preprints are often
              missing from CrossRef, so check these by hand
  error       the request failed

Exit code 1 when any reference is mismatch or error. Needs network access.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

API = "https://api.crossref.org/works"
AGENT = "rs_cite/0.3 (remote-sensing-skills)"
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s|>\]]+")
YEAR_RE = re.compile(r"\((\d{4})[a-z]?\)")


def references(text):
    """Reference strings in a Markdown text: list items and table rows, joined over wrapped lines."""
    refs, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("- ", "* ")) or (s.startswith("|") and not set(s) <= set("|-: ")):
            if cur:
                refs.append(cur)
            cur = s.lstrip("-* ").strip()
        elif cur and s and line[:1] in " \t" and not s.startswith("#"):
            cur += " " + s
        else:
            if cur:
                refs.append(cur)
            cur = None
    if cur:
        refs.append(cur)
    return [r for r in refs if DOI_RE.search(r) or YEAR_RE.search(r)]


def find_doi(text):
    m = DOI_RE.search(text)
    if not m:
        return None
    doi = m.group(0)
    while doi[-1] in ".,;" or (doi[-1] == ")" and doi.count("(") < doi.count(")")):
        doi = doi[:-1]  # trailing punctuation; DOIs may contain balanced brackets
    return doi


def parse(ref):
    """(title, year, doi) guessed from a reference string; any of them may be None."""
    doi = find_doi(ref)
    year = YEAR_RE.search(ref)
    title = None
    if year:
        rest = ref[year.end():].lstrip(". ")
        m = re.match(r"\*(.+?)\*", rest) or re.match(r"(.+?[.?!])(\s|$)", rest)
        if m:
            title = m.group(1).strip(" .")
    return title, (int(year.group(1)) if year else None), doi


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def similar(a, b):
    a, b = sorted((norm(a), norm(b)), key=len)
    if (len(a) >= 6 and b.startswith(a)) or (len(a) >= 15 and a in b):
        return 1.0  # one title is the other without its subtitle or a "Review article" prefix
    return SequenceMatcher(None, a, b).ratio()


def record_year(rec):
    for k in ("published-print", "issued", "published", "published-online"):
        parts = (rec.get(k) or {}).get("date-parts") or [[None]]
        if parts[0] and parts[0][0]:
            return parts[0][0]
    return None


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["message"]


def judge(title, year, rec):
    """Compare a parsed reference with a CrossRef record."""
    rtitle = (rec.get("title") or [""])[0]
    ryear = record_year(rec)
    out = {"doi": rec.get("DOI"), "found_title": rtitle, "found_year": ryear,
           "found_in": (rec.get("container-title") or [""])[0]}
    sim = similar(title, rtitle) if title else 0.0
    year_ok = (year is None or ryear is None or abs(year - ryear) <= 1  # online vs print year
               or "book" in (rec.get("type") or ""))  # e-book records carry the digital edition's year
    out["status"] = "verified" if sim >= 0.9 and year_ok else "mismatch"
    out["similarity"] = round(sim, 2)
    return out


def check(ref):
    title, year, doi = parse(ref)
    try:
        if doi:
            return judge(title, year, fetch("%s/%s" % (API, urllib.parse.quote(doi))))
        q = urllib.parse.urlencode({"query.bibliographic": ref[:400], "rows": 5})
        best = None
        for rec in fetch("%s?%s" % (API, q)).get("items", []):
            j = judge(title, year, rec)
            if best is None or (j["status"] == "verified") > (best["status"] == "verified") or (
                    j["status"] == best["status"] and j["similarity"] > best["similarity"]):
                best = j
        if best is None or (best["status"] != "verified" and best["similarity"] < 0.6):
            return {"status": "not_found"}
        return best
    except urllib.error.HTTPError as e:
        if e.code != 404:
            return {"status": "error", "note": "HTTP %s" % e.code}
        try:  # DOIs registered elsewhere (DataCite: datasets, reports) are not in CrossRef
            urllib.request.urlopen(urllib.request.Request(
                "https://doi.org/api/handles/" + urllib.parse.quote(doi), headers={"User-Agent": AGENT}), timeout=30)
            return {"status": "not_found", "note": "DOI exists but is not in CrossRef; check by hand"}
        except Exception:
            return {"status": "not_found", "note": "DOI does not resolve"}
    except Exception as e:  # network, timeout, bad JSON
        return {"status": "error", "note": str(e)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    results = []
    for path in a.files:
        try:
            text = open(path, encoding="utf-8").read()
        except OSError as e:
            print("error: %s" % e, file=sys.stderr)
            return 1
        for ref in references(text):
            results.append(dict(check(ref), file=path, ref=ref))
    if a.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print("[%-9s] %s: %s" % (r["status"], r["file"], r["ref"][:110]))
            if r["status"] in ("verified", "mismatch"):
                print("            → %s (%s) %s  doi:%s  sim %.2f" % (
                    r["found_title"][:90], r["found_year"], r["found_in"][:40], r["doi"], r["similarity"]))
            elif r.get("note"):
                print("            → %s" % r["note"])
        counts = {}
        for r in results:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        print("total %d: %s" % (len(results), ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
    return 1 if any(r["status"] in ("mismatch", "error") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
