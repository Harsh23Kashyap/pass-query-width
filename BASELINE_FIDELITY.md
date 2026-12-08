# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

Source: arXiv 2103.15994v1, Section 5.2, full-benchmark table (LaTeX source), NYC Taxi column, SUM, median relative error over 2000 random queries, 0.5% sample rate, 64 partitions: US 1.0%, ST 0.8%, AQP++ 0.2%, PASS-ESS 0.044%, PASS-BSS2x 0.16%. Figure 3 (NYC panel, read from the rendered image) shows PASS below US and ST at every partition count from 4 to 128. The reported ordering is US > ST > PASS.

## Ours

- Data: NYC TLC yellow taxi trips, January 2019, 7,696,617 rows (sha256 3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d). The paper says 7.7 million records, so the yellow file alone matches the count. Predicate column tpep_pickup_datetime, aggregation column trip_distance, as in the paper.
- No author code exists. src/pass1d.py is a separate numpy implementation (`separately implemented local validation` at best).
- Query generator: the paper does not state it on the pages read. Ours draws both endpoints uniformly over row ranks in pickup-time order.
- PASS partitioning: bisection on the maximum leaf cost with greedy leaf growth on a 0.5% uniform optimisation sample, checking only prefix and suffix sub-queries of each leaf, with no delta floor for meaningful queries. The paper uses a dynamic program with sample discretisation (Appendix A, skimmed only).
- PASS sampling: the same total sample as US (0.5% of rows), allocated to leaves in proportion to leaf size. This is a same-storage setting, closer to the paper's BSS settings than to ESS, so our PASS error is expected to sit above 0.044%.
- ST: 64 equal-depth strata with proportional allocation of the 0.5% sample.
- AQP++ is not reimplemented.
- Development slice only: 400 queries from seed 1000 and one synopsis seed (0). The paper used 2000 queries.

## Tolerance

Stated before running. The baseline passes if all three hold on the development slice:
1. Ordering: median relative error US > ST > PASS.
2. US within a factor of 2 of the reported 1.0% (0.5% to 2.0%), since US depends only on the sample rate and the query generator.
3. PASS below 0.2% (the reported AQP++ value, and above the reported BSS2x 0.16% would still pass), and at least 3 times lower than ST.
ST is allowed anywhere between PASS and US, because the paper's ST number for NYC (0.8%) sits close to US and our strata count may differ.

## Verdict

Run 2026-12-05, results/baseline-dev-1/summary.json, receipt results/baseline-dev-1.receipt.json.gz (runtime 5.3 s; the heavy lock wait was about 9 minutes). Median relative error over 400 development queries, one synopsis seed:

| Method | Ours | Bootstrap 95% CI | Reported |
|---|---|---|---|
| US | 1.26% | 1.18% to 1.33% | 1.0% |
| ST | 0.74% | 0.66% to 0.84% | 0.8% |
| PASS (same storage) | 0.218% | 0.192% to 0.251% | 0.044% (ESS), 0.16% (BSS2x) |

1. Ordering US > ST > PASS: met.
2. US within a factor of 2 of 1.0%: met (1.26%).
3. PASS below 0.2% and at least 3 times lower than ST: partly met. ST/PASS is 3.4, but PASS is 0.218%, 0.018 points over the 0.2% bound.

Decision: outside the stated tolerance on item 3, by a margin inside its own bootstrap interval. The ordering the extension depends on is reproduced. Absolute PASS error is about 5 times the reported ESS value; likely causes are our same-storage allocation (ESS uses more samples per query), the greedy partitioner and the missing delta floor. These were not tested. The extension compares methods inside our own implementation and does not rely on matching 0.044%. The baseline was not retuned after seeing the result.
