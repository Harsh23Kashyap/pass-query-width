"""Development-slice baseline: US, ST and PASS median relative error for SUM (pre-seal; never touches the evaluation seeds)."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import pass1d as p  # noqa: E402

RATE, K, DEV_QUERY_SEED, SYN_SEED, N_DEV = 0.005, 64, 1000, 0, 400


def main(out_dir):
    os.makedirs(out_dir, exist_ok=False)
    t0 = time.time()
    a = p.load_sorted()
    n = len(a)
    q = p.random_queries(n, N_DEV, np.random.default_rng(DEV_QUERY_SEED))
    truth = p.true_sums(a, q)
    rng = np.random.default_rng(SYN_SEED)
    us = p.uniform_estimates(a, q, RATE, rng)
    st_b = p.equal_depth_bounds(n, K)
    st = p.strata_estimates(p.stratified(a, st_b, RATE, rng), q)
    t1 = time.time()
    pb = p.adp_bounds(a, K, int(round(RATE * n)), rng)
    t_opt = time.time() - t1
    ps, exact = p.pass_estimates(a, pb, p.stratified(a, pb, RATE, rng), q)
    errs = {"US": p.rel_err(us, truth), "ST": p.rel_err(st, truth), "PASS": p.rel_err(ps, truth)}
    np.savez(os.path.join(out_dir, "dev_errors.npz"), q=q, truth=truth, **errs, pass_bounds=pb, exact=exact)
    summary = {
        "label": "actual local execution", "slice": "development", "n_rows": n, "n_queries": N_DEV,
        "query_seed": DEV_QUERY_SEED, "synopsis_seed": SYN_SEED, "rate": RATE, "k": K,
        "pass_leaves": int(len(pb) - 1), "pass_opt_seconds": round(t_opt, 2),
        "median_rel_err": {m: float(np.median(e)) for m, e in errs.items()},
        "median_exact_share_pass": float(np.median(exact / truth)),
        "seconds_total": round(time.time() - t0, 2),
    }
    with open(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
