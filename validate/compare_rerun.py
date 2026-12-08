"""Compare the clean rerun against results/extension under the PROTOCOL.md rule (1e-12 absolute). Writes the record once.

Usage: python validate/compare_rerun.py [--rerun-dir DIR] [--out-dir OUT] [commands ...]
Defaults: DIR results/rerun-1, OUT results (record OUT/rerun.json, refuses to overwrite).
"""
import argparse
import json
import os

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(PKG, "results", "extension")
TOL = 1e-12
SEEDS, BINS = (101, 102, 103), ("narrow", "medium", "wide")


def main(commands, rerun_dir, out_dir):
    B = os.path.join(rerun_dir, "results", "extension")
    diffs, compared = [], []
    for s in SEEDS:
        for b in BINS:
            x, y = np.load(os.path.join(A, f"seed{s}-{b}.npz")), np.load(os.path.join(B, f"seed{s}-{b}.npz"))
            for k in x.files:
                compared.append(f"seed{s}-{b}.npz:{k}")
                if x[k].shape != y[k].shape or np.max(np.abs(x[k].astype(float) - y[k].astype(float))) > TOL:
                    diffs.append(f"seed{s}-{b}.npz:{k}")
    ra = {(r["seed"], r["bin"]): r for r in json.load(open(os.path.join(A, "summary.json")))["rows"]}
    rb = {(r["seed"], r["bin"]): r for r in json.load(open(os.path.join(B, "summary.json")))["rows"]}
    for key, r in ra.items():
        for f in ("median_ST", "median_PASS", "median_exact_share", "share_pass_lower"):
            compared.append(f"summary.json#/rows/{key[0]}-{key[1]}/{f}")
            if key not in rb or abs(r[f] - rb[key][f]) > TOL:
                diffs.append(f"summary.json#/rows/{key[0]}-{key[1]}/{f}")
    rec = {"label": "clean rerun", "environment": "same locked venv (environment/.venv from uv.lock), python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, no new environment build",
           "run_dir": os.path.relpath(B, PKG), "commands": commands, "compared": compared,
           "excluded_fields": ["timings (progress.jsonl t)"], "tolerances": {"all compared fields": f"{TOL} absolute"},
           "methods_and_controls": ["PASS", "ST"], "matched": not diffs, "differences": diffs}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={not diffs} compared={len(compared)} differences={len(diffs)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun-dir", default=os.path.join(PKG, "results", "rerun-1"))
    ap.add_argument("--out-dir", default=os.path.join(PKG, "results"))
    ap.add_argument("commands", nargs="*")
    a = ap.parse_args()
    main(a.commands, os.path.abspath(a.rerun_dir), os.path.abspath(a.out_dir))
