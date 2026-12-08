# Feasibility

## Tools

- Python 3.12.13 (uv-managed CPython), uv 0.11.31 (Homebrew).
- numpy 2.2.6, pandas 2.3.3, pyarrow 21.0.0, pytest 8.4.2; full resolution in environment/uv.lock (13 packages).
- Install commands used: `cd environment && uv lock --python 3.12 && uv sync --python 3.12`.

## Inputs

| Input | Source | sha256 | Size |
|---|---|---|---|
| yellow_tripdata_2019-01.parquet | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet (downloaded 2026-12-05) | 3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d | 110,439,634 bytes, 7,696,617 rows |

Stored in the shared cache at cache/datasets/nyc-tlc-yellow-2019-01/, outside the package. NYC TLC terms of use: the TLC trip record page returned a 433-byte response to a script on 2026-12-05, so the terms were not read; this stays open.

## Preflight

- 6 of 6 tests in tests/test_pass1d.py pass (full-rate estimates equal the truth, leaf-aligned PASS queries are exact, the partitioner returns at most k leaves covering all rows, width queries stay in range, the extension runner refuses to start without a seal and refuses to overwrite).
- Development baseline: 5.3 s wall time on this laptop for load, sort, three synopses and 400 queries; the partitioner took 1.95 s. The sealed extension (3 synopsis seeds, 1200 queries) is estimated at under 1 minute (unrun).
