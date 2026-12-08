"""Sealed extension runner: PASS versus ST by query width. Refuses to start if the seal is broken or results exist."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import pass1d as p  # noqa: E402

RATE, K = 0.005, 64
QUERY_SEED = 20261205
SYNOPSIS_SEEDS = (101, 102, 103)
N_PER_BIN = 400
BINS = {"narrow": (0.1, 0.5), "medium": (1.0, 4.0), "wide": None}


def require_seal(pkg):
    path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(path):
        sys.exit("no seal at results/freeze.json; refusing to run")
    from prt.integrity import check_seal
    changed = check_seal(pkg)
    if changed:
        sys.exit(f"seal broken: {changed}")


def write_once(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1)


def main():
    require_seal(PKG)
    out = os.path.join(PKG, "results", "extension")
    os.makedirs(out, exist_ok=False)
    a = p.load_sorted()
    n = len(a)
    leaf = n / K
    qrng = np.random.default_rng(QUERY_SEED)
    queries = {}
    for name, w in BINS.items():
        width = None if w is None else (int(w[0] * leaf), int(w[1] * leaf))
        queries[name] = p.random_queries(n, N_PER_BIN, qrng, width=width)
    rows = []
    for seed in SYNOPSIS_SEEDS:
        rng = np.random.default_rng(seed)
        st_s = p.stratified(a, p.equal_depth_bounds(n, K), RATE, rng)
        pb = p.adp_bounds(a, K, int(round(RATE * n)), rng)
        ps_s = p.stratified(a, pb, RATE, rng)
        for name, q in queries.items():
            truth = p.true_sums(a, q)
            st = p.rel_err(p.strata_estimates(st_s, q), truth)
            est, exact = p.pass_estimates(a, pb, ps_s, q)
            ps = p.rel_err(est, truth)
            np.savez(os.path.join(out, f"seed{seed}-{name}.npz"), q=q, truth=truth, ST=st, PASS=ps, exact=exact)
            rows.append({"seed": seed, "bin": name, "median_ST": float(np.median(st)), "median_PASS": float(np.median(ps)),
                         "median_exact_share": float(np.median(exact / truth)), "share_pass_lower": float(np.mean(ps < st))})
            with open(os.path.join(out, "progress.jsonl"), "a") as f:
                f.write(json.dumps({"t": time.time(), **rows[-1]}) + "\n")
    write_once(os.path.join(out, "summary.json"), {"label": "actual local execution", "rows": rows})


if __name__ == "__main__":
    main()
