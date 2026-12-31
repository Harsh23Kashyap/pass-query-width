# PASS and query width: when do exact aggregates help?

[Study website](https://harsh23kashyap.github.io/pass-query-width/)

This is an independent study of one paper: Liang, Sintos, Shang and Krishnan, "Combining Aggregation and Sampling (Nearly) Optimally for Approximate Query Processing" (PASS), SIGMOD 2021, arXiv 2103.15994. The authors released no code, so everything here is a separate numpy implementation.

## Question

PASS answers a range SUM from exact aggregates on the partitions a query covers fully and from samples on the partly covered ones. If that is where its advantage over stratified sampling (ST) comes from, the advantage should vanish on queries narrower than one leaf partition.

## Finding

Data: NYC TLC yellow taxi trips, January 2019 (7,696,617 rows), SUM of trip_distance over pickup-time ranges, 0.5% sample, 64 partitions.

- Narrow queries (0.1 to 0.5 leaves wide): ST to PASS median relative error ratio 1.021, 95% bootstrap interval 0.919 to 1.132, over 1200 query and synopsis pairs (400 queries times 3 synopsis seeds). The interval lies inside the preregistered equivalence band of 0.8 to 1.25. Median exact share of the answer: 0.0.
- Control, wide queries: ratio 3.898 (3.498 to 4.421) over 1200 pairs, median exact share 0.941. The paper's ordering held.
- Medium queries (1 to 4 leaves): ratio 1.373 (1.226 to 1.531), median exact share 0.595.

Main limit: our PASS uses a greedy partitioner and proportional allocation, not the paper's dynamic program. On a 400-query development slice its wide-query error was 0.218%, about 5 times the reported 0.044% (PASS-ESS). The result describes the exact-aggregate mechanism as we built it, on one column, one aggregate and one sample rate.

## What was done

- Reproduced (partly): the NYC Taxi column. Development slice median relative error US 1.26%, ST 0.74%, PASS 0.218%; the ordering US > ST > PASS matches the paper. See BASELINE_FIDELITY.md.
- Extended and measured: the query-width cohort above, preregistered and sealed in PROTOCOL.md before the run (results/freeze.json).
- Checked: a validator that does not import our code passed 88 of 88 checks and rejected 7 of 7 planted corruptions; a rerun matched 81 of 81 fields within 1e-12 (same locked environment).
- Application: website/ shows the 64-stratum split between exact and sampled parts for any query of the 400 in a width bin, a per-seed table, and a JSON export of a query card.

Details: FINDINGS.md, CLAIMS.md, SUBSTANCE.md.

## How to run

Environment (Python 3.12, uv):

```
cd environment && uv sync --python 3.12 --frozen && cd ..
```

Download the parquet into the cache path named in src/pass1d.py and check its sha256 as described in environment/README.md.

```
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python scripts/analyze_extension.py
environment/.venv/bin/python validate/validate_extension.py
environment/.venv/bin/python -B scripts/rerun_extension.py
environment/.venv/bin/python -B validate/compare_rerun.py
```

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`npm run preview` serves on 127.0.0.1. Set SITE_BASE to the hosting path before `npm run build`.

## Evidence labels

- actual local execution: baseline dev slice, extension run, analysis
- locally frozen: PROTOCOL.md, src/pass1d.py, scripts/run_extension.py, tests, lock file (results/freeze.json)
- separately implemented local validation: validate/validate_extension.py
- clean rerun: results/rerun.json (same locked venv, not a fresh build)
- locally QA checked: website/ (qa/qa-report.json)
- unrun: AQP++, PASS-ESS allocation, COUNT and AVG, Intel and Instacart columns, the paper's dynamic program, a rerun in a freshly built environment
- awaiting deployment: the site

## Limits

See the limits list in FINDINGS.md. In short: an approximate PASS, one dataset column, one aggregate, one sample rate, one partition count; the validator checked saved outputs and truth but did not regenerate queries or recompute estimates.

## Licenses and credits

Our code is MIT (LICENSE). Data and paper terms are in DATA_AND_LICENSES.md; tools and design references in THIRD_PARTY_NOTICES.md.

This study was carried out with AI assistance. It is not affiliated with or endorsed by the paper's authors or the University of Chicago.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
