# Ideas

## Candidates

1. Query-width sweep: measure PASS against ST as query width shrinks below one leaf, to test whether the advantage comes from exact coverage of interior leaves. Uses only the reproduced NYC setting. Chosen.
2. Workload shift: optimise the partition for random queries, then evaluate on queries concentrated in one week or one time of day. Needs a second query generator and a definition of shift; more design work than the time box allows.
3. Sample allocation: compare proportional allocation (ours) against allocation that equalises the per-leaf cost, at the same storage. Would explain part of the gap to the reported ESS number, but it tests a detail of our reimplementation rather than a claim of the paper.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is AQP++ (Peng, Zhang, Wang, Pei, SIGMOD 2018), cited by the chosen paper as a baseline that also adds precomputed aggregates to a sample; whether it or later work reports error by query width was not checked.

## Chosen hypothesis

PASS's error advantage over stratified sampling at equal storage comes from answering fully covered leaves exactly. Prediction: on queries of width 0.1 to 0.5 leaves, the share of the true SUM answered exactly is near 0 and the ST/PASS median relative error ratio falls to 1.5 or below, while on queries with endpoints uniform over ranks it stays at 3 or above. If the narrow-query ratio stays at 3 or above, the mechanism is something else (for example leaf boundaries placed by value variance), and the hypothesis is rejected. These outcomes are told apart by the narrow-bin ratio and the exact-share mechanism check.
