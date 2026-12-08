# Protocol: PASS against stratified sampling by query width

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal` (results/freeze.json). Only the development slice in results/exposure-ledger.md was seen before the seal.

## Question

Does PASS's lower SUM error at equal storage come from answering fully covered leaves exactly, so that it disappears on queries narrower than one leaf?

## Hypothesis

On queries 0.1 to 0.5 leaves wide, the ST/PASS ratio of median relative error is 1.5 or below and the median share of the true SUM answered from exact aggregates is 0.05 or below; on queries with endpoints uniform over ranks the ratio is 3 or above.

## Data

NYC TLC yellow taxi trips, January 2019, 7,696,617 rows, sha256 3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d. Rows sorted by tpep_pickup_datetime (stable sort); aggregation column trip_distance. No rows are dropped.

## Evaluation cohort

Rule fixed now: query seed 20261205, drawn in the order narrow, medium, wide from one generator; 400 queries per bin; leaf width L = 7,696,617 / 64 rows. Narrow: width uniform over integers in [0.1 L, 0.5 L]. Medium: [1 L, 4 L]. Wide: both endpoints uniform over ranks (the baseline generator). Start uniform over valid positions. Synopsis seeds 101, 102, 103. The development slice (query seed 1000, synopsis seed 0, 400 wide queries) is not reused.

## Methods

src/pass1d.py as sealed. Sample rate 0.5% (38,483 rows), k = 64. PASS: bisection on the maximum leaf cost with greedy leaf growth on a 0.5% optimisation sample; exact SUM for fully covered leaves, scaled sample sum for partly covered leaves; proportional allocation of the 0.5% sample. Runner: scripts/run_extension.py, which checks the seal and refuses to overwrite results/extension/.

## Control

ST: 64 equal-depth strata, proportional allocation of the same 0.5% sample, same queries, same synopsis seed stream. ST is the strongest equal-storage baseline we have; it uses the same number of strata and the same sample size as PASS and differs only in leaf boundaries and in exact aggregates.

## Primary endpoint

R_narrow: median relative error of ST divided by median relative error of PASS on the narrow bin, with relative errors pooled over the 3 synopsis seeds (1200 query-synopsis pairs). Numerical target: R_narrow at or below 1.5 supports the hypothesis; at or above 3 rejects it.

## Analysis plan

- Independent unit: the query. Clustering: synopsis seed (3 clusters); the bootstrap resamples queries within each seed with the same query indices across methods (paired), and per-seed ratios are also reported.
- Interval: percentile bootstrap, 2000 resamples, rng seed 7, 95% interval on log R.
- Sample size: on the development slice (400 queries) the 95% half-width of log(ST/PASS) was 0.148, so a half-width of log(1.25) = 0.223 needs about 178 queries. 400 per bin is the smallest round count above 2 times that estimate; the factor 2 covers the unknown variance of narrow queries. Minimum detectable effect: a ratio differing from the threshold by a factor of 1.25.
- Discordant-pair floor: in the narrow bin, at least 50 of the 1200 pairs with PASS lower and at least 50 with ST lower; otherwise the paired comparison is degenerate and is reported as inconclusive.
- Tie: an interval for R_narrow wholly inside [1/1.25, 1.25] is reported as equivalence of the two methods on narrow queries.
- Inconclusive: R_narrow between 1.5 and 3, or an interval that crosses 1.5 or 3, or the wide-bin ratio below 3 (the baseline condition did not reproduce in the cohort).

## Secondary measures

R for the medium and wide bins; median exact share per bin (mechanism check: predicted at or below 0.05 for narrow, above 0.5 for wide); share of queries where PASS error is lower; per-seed ratios.

## Costs

Estimated under 1 minute of CPU on this laptop (development baseline: 5.3 s for one seed and 400 queries). Run through `python3 -m prt heavy`.

## Rerun tolerance

A clean rerun in a fresh venv from uv.lock must give identical median errors per seed and bin (same seeds, deterministic numpy generators); allowed difference 1e-12 absolute. Timings are excluded.

## Failure handling

A crash keeps its receipt and partial progress.jsonl; the fix goes in AMENDMENT-1.md and a new run directory. Results are never overwritten. A result outside the hypothesis is reported as it is.

## Validation scope

A separate validator will recompute medians, ratios and the bootstrap from the saved npz files without importing src/pass1d.py, and check truth against an independent prefix sum over the parquet. It does not check fidelity to the paper's partitioner, which has no released code.

## Unrun

- The sealed extension (scripts/run_extension.py) and its validator.
- Appendix A of the paper was skimmed only; our partitioner is a simpler approximation.
- AQP++, PASS-ESS allocation, COUNT and AVG, the Intel and Instacart columns.
- NYC TLC terms of use (page did not load for a script).
