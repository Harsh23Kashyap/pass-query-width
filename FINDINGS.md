# Findings: PASS against stratified sampling by query width

Paper: PASS (arXiv 2103.15994v1, SIGMOD 2021). Data: NYC TLC yellow taxi trips, January 2019, 7,696,617 rows, SUM of trip_distance over ranges of pickup time, 0.5% sample, 64 partitions. All numbers come from our own numpy implementation; the authors released no code.

## Primary result

On narrow queries (0.1 to 0.5 leaves wide), PASS and stratified sampling (ST) were equally accurate. The ratio of ST median relative error to PASS median relative error was 1.021, with a 95% bootstrap interval of 0.919 to 1.132 over 1200 query and synopsis pairs (400 queries times 3 synopsis seeds). The interval lies inside the preregistered equivalence band of 0.8 to 1.25, and the value is below the 1.5 threshold that supports the hypothesis. Median relative error: ST 8.06%, PASS 7.90%. PASS had the lower error on 611 of 1200 pairs, ST on 589 of 1200. Per-seed ratios were 1.018, 1.096 and 0.890.

Mechanism check: the median share of the true SUM answered from PASS's exact leaf aggregates was 0.0 on narrow queries, against a predicted ceiling of 0.05.

## Control and comparison bins

ST used 64 equal-depth strata and the same 0.5% sample, the same queries and the same synopsis seeds as PASS.

- Wide queries (both endpoints uniform over rows, the generator used for the baseline): ratio 3.898, interval 3.498 to 4.421, over 1200 pairs. Median error ST 0.907%, PASS 0.233%. PASS was lower on 959 of 1200 pairs. Median exact share 0.941. The preregistered condition of a ratio of 3 or above was met, so the paper's ordering held in this cohort.
- Medium queries (1 to 4 leaves): ratio 1.373, interval 1.226 to 1.531. Median error ST 2.16%, PASS 1.57%. Median exact share 0.595.

PASS's advantage over ST grew with the share of the answer it could read from exact aggregates (0.0, 0.595, 0.941 across the three bins).

## Baseline

On a separate development slice (400 wide queries, one synopsis seed), median relative error was US 1.26%, ST 0.74% and PASS 0.218%, against reported values of 1.0%, 0.8% and 0.044% (ESS) or 0.16% (BSS2x). The ordering US > ST > PASS reproduced. PASS missed our own preset bound of 0.2% by 0.018 points, and its absolute error is about 5 times the reported ESS value. Our PASS uses a same-storage sample allocation and a greedy partitioner in place of the paper's dynamic program, so we compare methods inside our implementation, not against the paper's absolute numbers.

## Checks

- A separate validator that does not import our implementation recomputed truth from its own prefix sum over the parquet and passed 88 of 88 checks; it rejected 7 of 7 planted corruptions and recomputed the narrow ratio as 1.0207, interval 0.919 to 1.132.
- A rerun of the sealed runner matched the first run on 81 of 81 compared fields within 1e-12, with timings excluded. It used the same locked virtual environment, not a freshly built one.

## What failed

Nothing in the sealed run failed and no amendment was needed. The baseline missed one of its three preset criteria by 0.018 points, as described above.

## Limits

- Our PASS is an approximation: bisection with greedy leaf growth, no delta floor, proportional allocation. The paper's dynamic program (Appendix A) was skimmed, not implemented.
- One dataset column (NYC Taxi), one aggregate (SUM), one sample rate (0.5%) and one partition count (64).
- The validator did not regenerate the queries from their seed or recompute the ST and PASS estimates; it checked the saved outputs and the truth.
- The medium-bin interval reaches 1.531, so the medium result is not tied to either threshold.

## Unrun

- AQP++, the PASS-ESS allocation, COUNT and AVG, and the Intel and Instacart columns.
- The paper's dynamic program partitioner.
- A rerun in a freshly built environment from uv.lock.
- A check of the NYC TLC terms of use (the page did not load for a script).
