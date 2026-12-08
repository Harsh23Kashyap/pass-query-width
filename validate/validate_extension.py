"""Independent validator for results/extension. Uses only numpy, pyarrow, PROTOCOL.md rules and the saved outputs.

Does not import src/pass1d.py or scripts/. Writes results/extension-validation.json (refuses to overwrite).
Usage: python validate/validate_extension.py [run_dir] [out_json] [--out-dir DIR]
--out-dir DIR writes DIR/extension-validation.json, so a second run leaves the recorded file alone.
The parquet path comes from STUDY_DATA if set, else ../../cache/datasets/... relative to the package.
"""
import argparse
import copy
import hashlib
import json
import os

import numpy as np
import pyarrow.parquet as pq

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("STUDY_DATA") or os.path.normpath(os.path.join(
    PKG, "..", "..", "cache", "datasets", "nyc-tlc-yellow-2019-01", "yellow_tripdata_2019-01.parquet"))
DATA_SHA = "3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d"
N_ROWS, K, N_PER_BIN = 7_696_617, 64, 400
SEEDS, BINS = (101, 102, 103), ("narrow", "medium", "wide")
TOL = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prefix_sums():
    t = pq.read_table(DATA, columns=["tpep_pickup_datetime", "trip_distance"])
    order = np.argsort(t.column("tpep_pickup_datetime").to_numpy(), kind="stable")
    v = t.column("trip_distance").to_numpy().astype(np.float64)[order]
    return np.concatenate([[0.0], np.cumsum(v)]), len(v)


def pooled(runs, b, key):
    return np.concatenate([runs[(s, b)][key] for s in SEEDS])


def bootstrap_ci(runs, b, reps=2000, seed=7):
    rng = np.random.default_rng(seed)
    logs = np.empty(reps)
    for r in range(reps):
        st, ps = [], []
        for s in SEEDS:
            d = runs[(s, b)]
            idx = rng.integers(0, len(d["ST"]), len(d["ST"]))
            st.append(d["ST"][idx]); ps.append(d["PASS"][idx])
        logs[r] = np.log(np.median(np.concatenate(st)) / np.median(np.concatenate(ps)))
    lo, hi = np.percentile(logs, [2.5, 97.5])
    return [float(np.exp(lo)), float(np.exp(hi))]


def check(runs, summary, analysis, ps, n, convention):
    """Return list of (name, ok, detail). Pure function of the inputs so corruption tests reuse it."""
    out = []
    add = lambda name, ok, detail="": out.append({"name": name, "ok": bool(ok), "detail": detail})
    leaf = n / K
    add("row count", n == N_ROWS, f"{n} rows")
    q0 = {b: runs[(SEEDS[0], b)]["q"] for b in BINS}
    for (s, b), d in sorted(runs.items()):
        q = d["q"]
        add(f"{s}/{b} counts", all(len(d[k]) == N_PER_BIN for k in ("q", "truth", "ST", "PASS", "exact")), f"{len(q)} queries")
        add(f"{s}/{b} cohort identical across seeds", np.array_equal(q, q0[b]))
        lo, hi = q[:, 0], q[:, 1]
        add(f"{s}/{b} endpoints valid", bool(np.all((lo >= 0) & (hi <= n) & (hi > lo))))
        w = hi - lo + (1 if convention == "inclusive" else 0)
        if b == "narrow":
            add(f"{s}/{b} width rule", bool(np.all((w >= int(0.1 * leaf)) & (w <= int(0.5 * leaf)))), f"width {w.min()} to {w.max()}")
        elif b == "medium":
            add(f"{s}/{b} width rule", bool(np.all((w >= int(1.0 * leaf)) & (w <= int(4.0 * leaf)))), f"width {w.min()} to {w.max()}")
        else:
            add(f"{s}/{b} width rule", bool(w.max() > 4 * leaf), f"max width {w.max()}")
        end = hi + 1 if convention == "inclusive" else hi
        truth = ps[end] - ps[lo]
        err = np.max(np.abs(truth - d["truth"]) / np.maximum(np.abs(truth), 1.0))
        add(f"{s}/{b} truth equals independent prefix sum", err < 1e-9, f"max rel diff {err:.2e}")
        add(f"{s}/{b} errors finite and non-negative", all(np.all(np.isfinite(d[k]) & (d[k] >= 0)) for k in ("ST", "PASS")))
        share = d["exact"] / d["truth"]
        add(f"{s}/{b} exact share in [0, 1]", bool(np.all((share >= -1e-9) & (share <= 1 + 1e-9))))
    rows = {(r["seed"], r["bin"]): r for r in summary["rows"]}
    add("summary has 9 rows", len(rows) == 9)
    for (s, b), d in runs.items():
        r = rows.get((s, b), {})
        rec = {"median_ST": np.median(d["ST"]), "median_PASS": np.median(d["PASS"]),
               "median_exact_share": np.median(d["exact"] / d["truth"]), "share_pass_lower": np.mean(d["PASS"] < d["ST"])}
        bad = [k for k, v in rec.items() if k not in r or abs(v - r[k]) > TOL]
        add(f"{s}/{b} summary row recomputed", not bad, f"mismatch {bad}" if bad else "")
    recomputed = {}
    for b in BINS:
        st, pa, ex, tr = (pooled(runs, b, k) for k in ("ST", "PASS", "exact", "truth"))
        R = np.median(st) / np.median(pa)
        rb = analysis["bins"][b]
        vals = {"pairs": len(st), "R": R, "median_ST": np.median(st), "median_PASS": np.median(pa),
                "median_exact_share": np.median(ex / tr), "pass_lower": int(np.sum(pa < st)),
                "st_lower": int(np.sum(st < pa)), "ties": int(np.sum(st == pa))}
        bad = [k for k, v in vals.items() if abs(v - rb[k]) > TOL]
        add(f"{b} pooled values recomputed", not bad, f"mismatch {bad}" if bad else f"R {R:.4f}, PASS lower {vals['pass_lower']} of {len(st)}")
        per = {str(s): np.median(runs[(s, b)]["ST"]) / np.median(runs[(s, b)]["PASS"]) for s in SEEDS}
        add(f"{b} per-seed R recomputed", all(abs(per[k] - rb["per_seed_R"][k]) <= TOL for k in per))
        recomputed[b] = {k: float(v) for k, v in vals.items()}
    return out, recomputed


def load(run_dir):
    return {(s, b): dict(np.load(os.path.join(run_dir, f"seed{s}-{b}.npz"))) for s in SEEDS for b in BINS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", default=os.path.join(PKG, "results", "extension"))
    ap.add_argument("out_json", nargs="?", default=None)
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()
    run_dir = os.path.abspath(args.run_dir)
    if args.out_json:
        out_path = os.path.abspath(args.out_json)
    elif args.out_dir:
        out_path = os.path.join(os.path.abspath(args.out_dir), "extension-validation.json")
    else:
        out_path = os.path.join(PKG, "results", "extension-validation.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    ana_path = os.path.join(PKG, "results", "extension-analysis.json")
    files = [os.path.join(run_dir, f"seed{s}-{b}.npz") for s in SEEDS for b in BINS] + [os.path.join(run_dir, "summary.json"), ana_path]
    inputs = {os.path.relpath(f, PKG): sha(f) for f in files}
    data_sha = sha(DATA)
    runs = load(run_dir)
    summary = json.load(open(os.path.join(run_dir, "summary.json")))
    analysis = json.load(open(ana_path))
    ps, n = prefix_sums()
    # pick the endpoint convention from the data rather than from producer code
    q, t = runs[(101, "narrow")]["q"], runs[(101, "narrow")]["truth"]
    half = np.max(np.abs(ps[q[:, 1]] - ps[q[:, 0]] - t)); incl = np.max(np.abs(ps[q[:, 1] + 1] - ps[q[:, 0]] - t))
    convention = "half-open [lo, hi)" if half <= incl else "inclusive"
    checks, rec = check(runs, summary, analysis, ps, n, convention)
    checks.insert(0, {"name": "parquet sha256 matches PROTOCOL.md", "ok": data_sha == DATA_SHA, "detail": data_sha})
    checks.insert(1, {"name": "endpoint convention inferred from truth", "ok": True, "detail": convention})
    ci = {b: bootstrap_ci(runs, b) for b in BINS}
    for b in BINS:
        a_ci = analysis["bins"][b]["ci95"]
        diff = max(abs(np.log(ci[b][0] / a_ci[0])), abs(np.log(ci[b][1] / a_ci[1])))
        checks.append({"name": f"{b} bootstrap 95% interval reproduced within 0.03 on log scale", "ok": bool(diff < 0.03),
                       "detail": f"ours {ci[b][0]:.4f} to {ci[b][1]:.4f}; reported {a_ci[0]:.4f} to {a_ci[1]:.4f}; resampling scheme is our reading of PROTOCOL.md"})
    nb = rec["narrow"]
    lo, hi = ci["narrow"]
    if 1 / 1.25 <= lo and hi <= 1.25:
        verdict = "equivalence on narrow queries; supports the hypothesis" if nb["R"] <= 1.5 else "equivalence"
    elif nb["R"] <= 1.5 and hi < 1.5 and rec["wide"]["R"] >= 3:
        verdict = "supports the hypothesis"
    elif nb["R"] >= 3 and lo > 3:
        verdict = "rejects the hypothesis"
    else:
        verdict = "inconclusive"
    floor = nb["pass_lower"] >= 50 and nb["st_lower"] >= 50
    checks.append({"name": "discordant-pair floor (50 each way, narrow)", "ok": floor, "detail": f"PASS lower {nb['pass_lower']}, ST lower {nb['st_lower']} of {nb['pairs']}"})
    checks.append({"name": "primary verdict recomputed", "ok": verdict == analysis["primary"]["verdict"], "detail": verdict})
    checks.append({"name": "primary value matches", "ok": abs(nb["R"] - analysis["primary"]["value"]) <= TOL, "detail": f"{nb['R']}"})

    def rejected(mutate):
        r2, s2, a2 = copy.deepcopy(runs), copy.deepcopy(summary), copy.deepcopy(analysis)
        mutate(r2, s2, a2)
        c, _ = check(r2, s2, a2, ps, n, convention)
        return not all(x["ok"] for x in c)

    def reorder_pass(r, s, a):
        r[(101, "narrow")]["PASS"] = np.random.default_rng(0).permutation(r[(101, "narrow")]["PASS"])

    def reorder_queries(r, s, a):
        d = r[(102, "medium")]; idx = np.random.default_rng(1).permutation(len(d["q"])); d["q"] = d["q"][idx]

    def score_change(r, s, a):
        r[(103, "wide")]["PASS"][:100] *= 0.5

    def membership_change(r, s, a):
        r[(101, "narrow")]["q"][5] = r[(101, "narrow")]["q"][6]; r[(101, "narrow")]["truth"][5] = r[(101, "narrow")]["truth"][6]

    def drop_query(r, s, a):
        r[(102, "narrow")] = {k: v[:-1] for k, v in r[(102, "narrow")].items()}

    def label_flip_methods(r, s, a):
        d = r[(102, "wide")]; d["ST"], d["PASS"] = d["PASS"].copy(), d["ST"].copy()

    def label_flip_bins(r, s, a):
        for sd in SEEDS:
            r[(sd, "narrow")], r[(sd, "medium")] = r[(sd, "medium")], r[(sd, "narrow")]

    tests = [("reorder PASS errors within one file", reorder_pass), ("reorder query rows", reorder_queries),
             ("score change: halve 100 PASS errors", score_change), ("membership change: replace one query", membership_change),
             ("membership change: drop one query", drop_query), ("label flip: swap ST and PASS", label_flip_methods),
             ("label flip: swap narrow and medium bins", label_flip_bins)]
    corruption = [{"name": name, "rejected": rejected(fn)} for name, fn in tests]
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corruption)
    inputs[os.path.relpath(DATA, PKG)] = data_sha
    record = {"validator": "validate/validate_extension.py", "run_dir": os.path.relpath(run_dir, PKG), "inputs": inputs,
              "passed": passed, "checks": checks, "corruption_tests": corruption,
              "recomputed": {"primary_endpoint": nb["R"], "primary_ci95": ci["narrow"], "verdict": verdict, "bins": rec, "ci95": ci},
              "not_checked": ["query regeneration from seed 20261205 (generator details not in PROTOCOL.md)",
                              "ST and PASS estimates themselves (would need the producer's synopses); fidelity to the paper's partitioner"]}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed={passed} checks_ok={sum(c['ok'] for c in checks)}/{len(checks)} rejected={sum(c['rejected'] for c in corruption)}/{len(corruption)} R_narrow={nb['R']:.4f}")


if __name__ == "__main__":
    main()
