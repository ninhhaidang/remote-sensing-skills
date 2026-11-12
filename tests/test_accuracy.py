"""rs_accuracy.py against the worked example in Olofsson et al. 2014 (deforestation area 21,158 ± 6,158 ha)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "rs-valid" / "scripts"))
import rs_accuracy  # noqa: E402


class Olofsson2014(unittest.TestCase):
    def test_worked_example(self):
        n = [[66, 0, 5, 4], [0, 55, 8, 12], [1, 0, 153, 11], [2, 1, 9, 313]]
        r = rs_accuracy.estimate(n, [200000, 150000, 3200000, 6450000])  # pixels
        d = r["classes"][0]  # deforestation
        self.assertAlmostEqual(r["oa"], 0.95, places=2)
        self.assertAlmostEqual(r["oa_ci"], 0.02, places=2)
        self.assertAlmostEqual(d["ua"], 0.88, places=2)
        self.assertAlmostEqual(d["ua_ci"], 0.07, places=2)
        self.assertAlmostEqual(d["pa"], 0.75, places=2)
        self.assertAlmostEqual(d["pa_ci"], 0.21, places=2)
        self.assertEqual(round(d["area"]), 235086)          # pixels; 21,158 ha at 0.09 ha
        self.assertEqual(round(d["area_ci"] * 0.09), 6158)  # ha


if __name__ == "__main__":
    unittest.main()
