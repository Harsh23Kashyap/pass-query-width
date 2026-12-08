"""Clean rerun of the sealed runner into a fresh folder without editing it.

The sealed runner writes to <PKG>/results/extension. This driver checks the seal on the real package,
then points the runner's PKG at the output folder so the outputs land in <out-dir>/results/extension.
Run with python -B and PYTHONDONTWRITEBYTECODE=1 so no bytecode cache is read or written.

Usage: python -B scripts/rerun_extension.py [--out-dir DIR]   (default results/rerun-1; DIR must not exist)
The parquet path comes from STUDY_DATA if set, else ../../cache/datasets/... relative to the package.
It is passed to the sealed p.load_sorted(path), so src/pass1d.py is not edited.
"""
import argparse
import hashlib
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("STUDY_DATA") or os.path.normpath(os.path.join(
    PKG, "..", "..", "cache", "datasets", "nyc-tlc-yellow-2019-01", "yellow_tripdata_2019-01.parquet"))
sys.path.insert(0, os.path.normpath(os.path.join(PKG, "..", "..", "toolkit")))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as rx  # noqa: E402


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=os.path.join(PKG, "results", "rerun-1"))
    base = os.path.abspath(ap.parse_args().out_dir)
    if sha(DATA) != rx.p.DATA_SHA256:
        sys.exit(f"parquet sha256 mismatch at {DATA}")
    os.makedirs(os.path.join(base, "results"), exist_ok=False)
    seal_check, load = rx.require_seal, rx.p.load_sorted
    rx.require_seal = lambda _pkg: seal_check(PKG)
    rx.p.load_sorted = lambda: load(DATA)
    rx.PKG = base
    rx.main()


if __name__ == "__main__":
    main()
