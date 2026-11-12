"""rs_cite.py parsing and matching, without network access."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "rs-research" / "scripts"))
import rs_cite  # noqa: E402

TEXT = """# Note

Some prose with a year (2020) that is not a reference.

- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land
  change. *Remote Sensing of Environment* 148, 42–57.
  doi:10.1016/j.rse.2014.02.015
- Kruse, F. A. et al. (1993). The spectral image processing system (SIPS). *RSE* 44, 145–163.
  doi:10.1016/0034-4257(93)90013-n
- Hanssen, R. F. (2001). *Radar Interferometry: Data Interpretation and Error Analysis*. Kluwer.
- a bullet without year or DOI

| Key | Reference | DOI / URL | Accessed | Read |
|---|---|---|---|---|
| Zhu2014 | Zhu & Woodcock (2014). Continuous change detection. RSE. | https://doi.org/10.1016/j.rse.2014.01.011 | 2026-11-12 | full text |
"""


class Parsing(unittest.TestCase):
    def test_references_and_fields(self):
        refs = rs_cite.references(TEXT)
        self.assertEqual(len(refs), 4)  # prose, the plain bullet and the table header are skipped
        title, year, doi = rs_cite.parse(refs[0])
        self.assertEqual((year, doi), (2014, "10.1016/j.rse.2014.02.015"))
        self.assertTrue(title.startswith("Good practices") and title.endswith("land change"))
        self.assertEqual(rs_cite.parse(refs[1])[2], "10.1016/0034-4257(93)90013-n")  # brackets kept
        self.assertEqual(rs_cite.parse(refs[2])[0], "Radar Interferometry: Data Interpretation and Error Analysis")
        self.assertEqual(rs_cite.parse(refs[3])[2], "10.1016/j.rse.2014.01.011")
        self.assertEqual(rs_cite.find_doi("(doi:10.1000/abc)."), "10.1000/abc")

    def test_judge(self):
        rec = {"title": ["Radar Interferometry"], "DOI": "10.1007/0-306-47633-9", "type": "monograph",
               "issued": {"date-parts": [[2001]]}}
        ok = rs_cite.judge("Radar Interferometry: Data Interpretation and Error Analysis", 2001, rec)
        self.assertEqual(ok["status"], "verified")  # subtitle missing from the record
        rec = {"title": ["A different paper about radar"], "issued": {"date-parts": [[2001]]}}
        self.assertEqual(rs_cite.judge("Radar Interferometry", 2001, rec)["status"], "mismatch")
        rec = {"title": ["Good practices for estimating area"], "issued": {"date-parts": [[2019]]}}
        self.assertEqual(rs_cite.judge("Good practices for estimating area", 2014, rec)["status"], "mismatch")


if __name__ == "__main__":
    unittest.main()
