"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Run with the package venv (numpy is needed to read the saved query arrays)."""
import hashlib
import json
import os

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
BINS = ("narrow", "medium", "wide")
SEEDS = (101, 102, 103)
ROWS = 7696617
STRATA = 64


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def sig(x):
    """Six significant digits: the page shows at most four, and the file stays small enough to load fast on a phone."""
    return float(f"{float(x):.6g}")


def cases_from_results():
    cases = {}
    for b in BINS:
        arrays = [np.load(os.path.join(PKG, "results", "extension", f"seed{s}-{b}.npz")) for s in SEEDS]
        q, truth = arrays[0]["q"], arrays[0]["truth"]
        for a in arrays[1:]:
            assert (a["q"] == q).all() and (a["truth"] == truth).all(), "queries differ across synopsis seeds"
        cases[b] = [{"i": i, "lo": int(q[i, 0]), "hi": int(q[i, 1]), "truth": round(float(truth[i]), 2),
                     "ST": [sig(a["ST"][i]) for a in arrays], "PASS": [sig(a["PASS"][i]) for a in arrays],
                     "exact_share": [sig(a["exact"][i] / truth[i]) for a in arrays]} for i in range(len(truth))]
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "rows": ROWS, "strata": STRATA, "seeds": list(SEEDS),
            "bins": {b: {k: analysis["bins"][b][k] for k in ("pairs", "R", "ci95", "median_ST", "median_PASS", "median_exact_share")} for b in BINS},
            "cases": cases_from_results()}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
