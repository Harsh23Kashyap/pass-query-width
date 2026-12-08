# Gap

## Demonstrated

On NYC Taxi (7.7 million January 2019 trips), Intel Berkeley sensor readings and Instacart orders, PASS (a partition tree with exact per-leaf aggregates and per-leaf samples) gives lower median relative error than uniform sampling, stratified sampling and AQP++ for COUNT, SUM and AVG over 2000 random range queries at a 0.5% sample rate and 64 partitions (NYC SUM: 0.044% against 1.0% for uniform sampling). Assumptions: one predicate column for the reproduced 1D result, a query generator not described on the pages read, and the expected workload of "meaningful" queries with at least delta N tuples per partial overlap.

## Reproducible here

The NYC SUM column only. The Intel host refused connections and Instacart needs a Kaggle login. No author code exists, so our numbers come from a separate numpy implementation. On 400 development queries our implementation reproduces the ordering US (1.26%) > ST (0.74%) > PASS (0.218%), with PASS about 5 times above the reported ESS value (see BASELINE_FIDELITY.md).

## Weakness

The paper says PASS "is sensitive to the expected workload", but the accuracy evaluation uses random queries plus one kind of challenging query. With endpoints spread over the whole table, a typical query covers many leaves exactly; in our development run the median query got 95% of its true SUM from exact leaf aggregates. Queries narrower than one leaf get no exact part, so the method's main advantage should disappear for them. The paper does not report error as a function of query width.

## Prior work

The paper's own Section 5.3 to 5.5 (skimmed) compares partitioning schemes and challenging queries; we did not find a width sweep on the pages read. AQP++ (Peng et al., SIGMOD 2018) combines precomputed aggregates with samples in the same way and has the same coverage dependence. No search of later work was done at quick depth.

## Outcomes

- Useful: the ST/PASS error ratio falls from above 3 on wide queries to 1.5 or below on queries narrower than half a leaf, with the exact share near 0 in that bin. This would show where the advantage comes from and where a user should not expect it.
- Tie: the ratio on narrow queries lands between 1.5 and 3, or its interval spans both sides.
- Failure of the hypothesis: the ratio stays at 3 or above on narrow queries, meaning the variance-aware leaf boundaries help even without exact coverage.
