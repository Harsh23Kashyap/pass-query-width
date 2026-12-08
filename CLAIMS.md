# Claims

Every sentence and number for the site or the email. Machine-readable copy with evidence pointers and display values: claims.json.

| Id | Claim | Label | Evidence |
|---|---|---|---|
| C1 | On queries 0.1 to 0.5 leaves wide, the ratio of ST to PASS median relative error was 1.021, 95% interval 0.919 to 1.132, over 1200 query and synopsis pairs. | actual local execution | results/extension-analysis.json primary |
| C2 | On narrow queries, median relative error was 8.06% for ST and 7.90% for PASS; PASS was lower on 611 of 1200 pairs and ST on 589 of 1200. | actual local execution | results/extension-analysis.json bins/narrow |
| C3 | The median share of the narrow-query answer read from exact leaf aggregates was 0.0. | actual local execution | results/extension-analysis.json bins/narrow/median_exact_share |
| C4 | On wide queries the ratio was 3.898, 95% interval 3.498 to 4.421; median error was 0.907% for ST and 0.233% for PASS, and PASS was lower on 959 of 1200 pairs. | actual local execution | results/extension-analysis.json bins/wide |
| C5 | On medium queries (1 to 4 leaves) the ratio was 1.373, 95% interval 1.226 to 1.531; median error was 2.16% for ST and 1.57% for PASS. | actual local execution | results/extension-analysis.json bins/medium |
| C6 | Median exact share rose from 0.0 on narrow queries to 0.595 on medium and 0.941 on wide queries. | actual local execution | results/extension-analysis.json median_exact_share per bin |
| C7 | Per-seed narrow ratios were 1.018, 1.096 and 0.890. | actual local execution | results/extension-analysis.json bins/narrow/per_seed_R |
| C8 | On a 400-query development slice, median relative error was US 1.26%, ST 0.74% and PASS 0.218%, against reported values of 1.0%, 0.8% and 0.044%. | actual local execution | results/baseline-dev-1/summary.json, BASELINE_FIDELITY.md |
| C9 | A separate validator passed 88 of 88 checks and rejected 7 of 7 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C10 | A rerun of the sealed runner in the same locked environment matched 81 of 81 fields within 1e-12. | clean rerun | results/rerun.json |
| C11 | The data are 7,696,617 NYC yellow taxi trips from January 2019, with a 0.5% sample and 64 partitions. | actual local execution | PROTOCOL.md, results/extension/summary.json |
| C12 | AQP++, the PASS-ESS allocation, COUNT and AVG, the Intel and Instacart columns, and the paper's dynamic program were not run. | unrun | PROTOCOL.md |

The result does not contradict the paper: the wide-query ordering reproduced, and the narrow-query bin is a setup the paper's reported benchmark did not isolate on the pages we read.
