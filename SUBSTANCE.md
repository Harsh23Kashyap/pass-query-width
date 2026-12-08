# Substance

## What an expert learns

In our reimplementation on NYC Taxi SUM queries, PASS's error advantage over equal-depth stratified sampling tracks the share of the answer read from exact leaf aggregates: the ST to PASS ratio is 3.898 on wide queries and 1.021 (interval 0.919 to 1.132) on queries narrower than one leaf, where that share is 0.0.

## Strongest objection

Our PASS is not the paper's PASS. It uses a greedy partitioner without the delta floor and a same-storage proportional allocation, and its wide-query error (0.218% on the development slice) is about 5 times the reported 0.044%. The paper's dynamic program might place leaf boundaries or allocate samples so that partly covered leaves get lower variance than ST strata, which would give PASS an edge on narrow queries that our version cannot show. The result is about the exact-aggregate mechanism as we built it, on one column, one aggregate and one sample rate.

## Auditor verdict

Accept. The claims trace to saved results (12 of 12), the wide control reproduced the paper's ordering, and validation (88 of 88) and the rerun (81 of 81) passed. The objection above limits the result to our partitioner; it does not make the result thin.
