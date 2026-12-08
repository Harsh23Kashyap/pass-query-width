"""Primary endpoint and secondary measures from results/extension/*.npz, as PROTOCOL.md's analysis plan defines them."""
import json
import os

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "extension")
SEEDS = (101, 102, 103)
BINS = ("narrow", "medium", "wide")
B, BOOT_SEED = 2000, 7


def load(seed, name):
    d = np.load(os.path.join(RUN, f"seed{seed}-{name}.npz"))
    return d["ST"], d["PASS"], d["exact"] / d["truth"]


def ratio(st, ps):
    return float(np.median(st) / np.median(ps))


def main():
    rng = np.random.default_rng(BOOT_SEED)
    out = {"label": "actual local execution", "run_dir": "results/extension", "bins": {}}
    for name in BINS:
        per = [load(s, name) for s in SEEDS]
        st = np.concatenate([x[0] for x in per])
        ps = np.concatenate([x[1] for x in per])
        share = np.concatenate([x[2] for x in per])
        n = len(per[0][0])
        logs = np.empty(B)
        for b in range(B):
            idx = [rng.integers(0, n, n) for _ in SEEDS]
            bst = np.concatenate([per[i][0][j] for i, j in enumerate(idx)])
            bps = np.concatenate([per[i][1][j] for i, j in enumerate(idx)])
            logs[b] = np.log(np.median(bst) / np.median(bps))
        lo, hi = np.exp(np.percentile(logs, [2.5, 97.5]))
        out["bins"][name] = {
            "pairs": int(len(st)), "R": ratio(st, ps), "ci95": [float(lo), float(hi)],
            "median_ST": float(np.median(st)), "median_PASS": float(np.median(ps)),
            "median_exact_share": float(np.median(share)),
            "pass_lower": int(np.sum(ps < st)), "st_lower": int(np.sum(st < ps)), "ties": int(np.sum(st == ps)),
            "per_seed_R": {str(s): ratio(per[i][0], per[i][1]) for i, s in enumerate(SEEDS)},
        }
    nb, wb = out["bins"]["narrow"], out["bins"]["wide"]
    lo, hi = nb["ci95"]
    if nb["pass_lower"] < 50 or nb["st_lower"] < 50:
        verdict = "inconclusive: discordant-pair floor not met"
    elif wb["R"] < 3:
        verdict = "inconclusive: wide-bin ratio below 3"
    elif lo >= 1 / 1.25 and hi <= 1.25:
        verdict = "equivalence on narrow queries; supports the hypothesis"
    elif hi <= 1.5:
        verdict = "supports the hypothesis"
    elif lo >= 3:
        verdict = "rejects the hypothesis"
    else:
        verdict = "inconclusive: R_narrow or its interval lies between or crosses 1.5 and 3"
    out["primary"] = {"name": "R_narrow", "value": nb["R"], "ci95": nb["ci95"], "target": "<= 1.5 supports, >= 3 rejects",
                      "verdict": verdict}
    with open(os.path.join(PKG, "results", "extension-analysis.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["primary"]), json.dumps({k: (v["R"], v["ci95"], v["median_exact_share"]) for k, v in out["bins"].items()}))


if __name__ == "__main__":
    main()
