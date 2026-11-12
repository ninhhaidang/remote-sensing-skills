#!/usr/bin/env python3
"""Map accuracy and error-adjusted area from a stratified random sample.

Usage:
  python .rs/bin/rs_accuracy.py samples.csv [--unit ha]

The strata are the map classes. CSV: header "map,<class 1>,...,<class k>,area",
then one row per map class: its name, the count of sample units per reference
class (same class order as the header), and the mapped area of the class.

Prints Markdown tables: estimated area proportions, overall / user's /
producer's accuracy and area per class, each with a 95 % confidence interval.
Estimators: Olofsson et al. 2014, Remote Sensing of Environment 148:42-57.
"""
import argparse
import csv
import sys
from math import sqrt

Z = 1.96


def read_samples(path):
    with open(path, newline="") as f:
        rows = [[c.strip() for c in r] for r in csv.reader(f) if any(c.strip() for c in r)]
    if len(rows) < 3 or rows[0][-1].lower() != "area":
        raise ValueError("expected header 'map,<classes...>,area' and at least two class rows")
    classes = rows[0][1:-1]
    if [r[0] for r in rows[1:]] != classes:
        raise ValueError("row names must equal the header classes, in the same order: %s" % classes)
    try:
        n = [[int(c) for c in r[1:-1]] for r in rows[1:]]
        area = [float(r[-1]) for r in rows[1:]]
    except ValueError as e:
        raise ValueError("counts must be integers and areas numbers: %s" % e)
    for name, r, a in zip(classes, n, area):
        if len(r) != len(classes):
            raise ValueError("row '%s' has %d counts, expected %d" % (name, len(r), len(classes)))
        if min(r) < 0 or sum(r) < 2:
            raise ValueError("stratum '%s' needs at least 2 sample units and no negative counts" % name)
        if a <= 0:
            raise ValueError("stratum '%s' needs a mapped area > 0" % name)
    return classes, n, area


def estimate(n, area):
    """n[i][j]: units mapped as class i with reference class j. area[i]: mapped area of class i."""
    k, total = len(n), sum(area)
    W = [a / total for a in area]
    ni = [sum(r) for r in n]
    f = [[n[i][j] / ni[i] for j in range(k)] for i in range(k)]

    def v(i, j):  # variance of the proportion of stratum i with reference class j
        return f[i][j] * (1 - f[i][j]) / (ni[i] - 1)

    p = [[W[i] * f[i][j] for j in range(k)] for i in range(k)]
    col = [sum(p[i][j] for i in range(k)) for j in range(k)]
    per_class = []
    for j in range(k):
        se_col = sqrt(sum(W[i] ** 2 * v(i, j) for i in range(k)))
        pa = p[j][j] / col[j] if col[j] else float("nan")
        pa_se = sqrt(W[j] ** 2 * (1 - pa) ** 2 * v(j, j) + pa ** 2 * sum(
            W[i] ** 2 * v(i, j) for i in range(k) if i != j)) / col[j] if col[j] else float("nan")
        per_class.append({"n": ni[j], "ua": f[j][j], "ua_ci": Z * sqrt(v(j, j)),
                          "pa": pa, "pa_ci": Z * pa_se, "mapped": area[j],
                          "area": total * col[j], "area_ci": Z * total * se_col})
    return {"p": p, "oa": sum(p[j][j] for j in range(k)),
            "oa_ci": Z * sqrt(sum(W[i] ** 2 * v(i, i) for i in range(k))), "classes": per_class}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("samples")
    ap.add_argument("--unit", default="units", help="area unit of the 'area' column, e.g. ha")
    a = ap.parse_args()
    try:
        classes, n, area = read_samples(a.samples)
    except (OSError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    r = estimate(n, area)
    print("Stratified estimators (Olofsson et al. 2014); intervals are 95 %% (±%.2f SE). "
          "Sample: %d units in %d strata." % (Z, sum(c["n"] for c in r["classes"]), len(classes)))
    print("\nOverall accuracy: %.4f ± %.4f\n" % (r["oa"], r["oa_ci"]))
    print("| Class | n (map) | User's acc. | Producer's acc. | Mapped area (%s) | Estimated area (%s) |"
          % (a.unit, a.unit))
    print("|---|---|---|---|---|---|")
    for name, c in zip(classes, r["classes"]):
        print("| %s | %d | %.4f ± %.4f | %.4f ± %.4f | %.6g | %.6g ± %.6g |" % (
            name, c["n"], c["ua"], c["ua_ci"], c["pa"], c["pa_ci"], c["mapped"], c["area"], c["area_ci"]))
    print("\nEstimated area proportions (rows: map, columns: reference)\n")
    print("| map \\ ref | " + " | ".join(classes) + " |")
    print("|---|" + "---|" * len(classes))
    for name, row in zip(classes, r["p"]):
        print("| %s | " % name + " | ".join("%.5f" % x for x in row) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
