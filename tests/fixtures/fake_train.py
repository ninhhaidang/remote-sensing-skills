"""Fake training script for tests: reads the run config and writes
metrics.json with a deterministic score derived from the config."""
import json
import math
import os
import sys


def load(path):
    sys.path.insert(0, os.path.join(os.getcwd(), ".rs", "bin"))
    import rslib
    return rslib.load_yaml(path)


def main():
    run_dir = sys.argv[sys.argv.index("--run-dir") + 1]
    cfg = load(os.path.join(run_dir, "config.yaml"))
    lr = float(cfg["train"]["lr"])
    score = 0.70 - 0.01 * abs(math.log10(lr) + 3)
    if cfg["data"].get("use_sar"):
        score += 0.03
    if not cfg["train"].get("augment", True):
        score -= 0.002
    seeds = {}
    for s in range(3):
        jitter = ((int(os.environ.get("RS_RUN_ID", "0")) * 7 + s * 13) % 5 - 2) * 0.001
        seeds[str(s)] = {"miou": round(score + jitter, 5), "f1": round(score + 0.1 + jitter, 5)}
    with open(os.path.join(run_dir, "metrics.json"), "w") as f:
        json.dump({"split": "val", "seeds": seeds}, f)
    print("wrote metrics", seeds["0"])


if __name__ == "__main__":
    main()
