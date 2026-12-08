# Paper selection

Speed-first rule for this package: shortlist at most 2 papers, take the first that passes the feasibility gate, and look at up to 2 more only if both fail. Gate: CPU-only Apple laptop, free tools, pip or npm installable code, public data, primary experiment under 30 minutes including its clean rerun (about 15 minutes per run, estimated conservatively), and a scale at which the effect still shows. The professor has not named or offered a paper. Candidates 1 and 2 failed, so candidates 3 and 4 were examined; candidate 3 is chosen.

Substance scores use the standard weights: scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10. Only papers that pass the gate get scores.

## Candidate 1: ActiveClean: Interactive Data Cleaning While Learning Convex Loss Models

- Venue and year: arXiv preprint 1601.03797v1 (2016); the arXiv comment says "Pre-print".
- Authors (arXiv record): Sanjay Krishnan (first author), Jiannan Wang, Eugene Wu, Michael J. Franklin, Ken Goldberg. Affiliations not verified in this stage; the preprint was not opened.
- Open access: https://arxiv.org/abs/1601.03797
- Code: https://github.com/sjyk/activeclean, commit 4c09cb4d0488c018293aa6750a9ad0173c749f6c (2016-07-19). No LICENSE file. The repository holds a Django demo interface (Python 2 .pyc files, a sqlite database, four pickle files under interface/diag/) and a one-line README. It does not contain the paper's experiment code.
- Data and license: not checked, because the artifact check failed first.
- Feasibility gate: authorship pass; access pass; artifact FAIL (no license, no experiment code, Python 2, pickle files we may not load); data not checked; compute fit not checked; scale not checked.
- Result: fails the gate.

## Candidate 2: AlphaClean: Automatic Generation of Data Cleaning Pipelines

- Venue and year: arXiv 1904.11827v2 (2019).
- Authors (arXiv record): Sanjay Krishnan (first author), Eugene Wu. Affiliations not verified in this stage.
- Open access: https://arxiv.org/abs/1904.11827
- Code: https://github.com/sjyk/alphaclean, commit 3a9831483c8b051d4ad607e52ff2e295c11e55df (2017-08-21). No LICENSE file. The README calls it "a Python 2 library" and pins 2017 packages (numpy 1.12.1, pandas 0.20.1, scikit-learn 0.18.1, gensim 2.2.0). resources/disclaimer.txt points to a GoogleNews word2vec binary described as "trained on proprietary systems". The last commit predates the arXiv paper by about 20 months, so it is not clear that the repository matches the paper's evaluation.
- Data and license: the repository ships CSV and text files under datasets/ with no stated license.
- Feasibility gate: authorship pass; access pass; artifact FAIL (no license, Python 2 with 2017 pins that will not install on a current Python, code version unmatched to the paper); data FAIL (no license stated); compute fit not checked; scale not checked.
- Result: fails the gate.

## Candidate 3: Combining Aggregation and Sampling (Nearly) Optimally for Approximate Query Processing (PASS)

- Venue and year: SIGMOD 2021 (the source's acmBooktitle reads "Proceedings of the 2021 International Conference on Management of Data (SIGMOD '21)"); arXiv 2103.15994v1.
- Authors and affiliations (from the arXiv source, main.tex): Xi Liang (University of Chicago), Stavros Sintos (University of Chicago), Zechao Shang (Snowflake Computing; a source comment says the work was mainly done at the University of Chicago), Sanjay Krishnan (University of Chicago, last author).
- Open access: https://arxiv.org/abs/2103.15994
- Code: no released code. The paper's source has no code link, and a GitHub repository search for the method name returned 0 results on 2026-12-05. The method (a partition tree of exact SUM, COUNT, MIN, MAX aggregates with stratified samples at the leaves, partitioned by an approximate dynamic program) is specified in Sections 3 and 4 with proofs in the appendix, so it can be reimplemented with numpy and pandas from pip. The reproduction will be a separate implementation, and baseline fidelity is the main risk.
- Data and license: NYC Taxi and Limousine Commission yellow taxi trip records for January 2019, public at https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet (HTTP 200, 110,439,634 bytes, checked 2026-12-05); published by the NYC Taxi and Limousine Commission; its terms of use were not read in this stage and must be recorded before the baseline. The Intel Berkeley lab dataset host (db.csail.mit.edu) refused connections on 2026-12-05, and Instacart data sits behind a Kaggle login, so only the NYC column of the result is reproducible.
- Feasibility gate: authorship pass (professor is last author, all UChicago at the time); access pass; artifact pass as a reimplementation only (no author code, numpy and pandas from pip, no compile step); data pass for NYC; compute fit pass by estimate (7.7 million rows sorted once, 2000 range queries answered from prefix sums, partitioning optimised on a 0.5% sample of about 38,000 rows with k = 64; estimated under 10 minutes per run in Python, unrun); scale pass (the paper's figure of median relative error against number of partitions shows the PASS advantage over uniform sampling at every partition count from 4 to 128, so a smaller k or a subsample can still show it).
- Substance scores: scientific value 22 of 30 (a clear accuracy claim against three baselines with stated error formulas); centrality 20 of 25 (query processing over uncertain data, in his group's current direction on accuracy guarantees for queries); headroom 15 of 20 (the paper leaves the query generator unspecified and only tests random and one kind of "challenging" query, so workload sensitivity is open); scale invariance 13 of 15 (the effect is a ratio of errors at a fixed sample rate and should hold on a subsample); application and fit 8 of 10 (pure CPU numpy work on a public table). Total 78 of 100.
- Result: passes the gate.

## Candidate 4: Fast and Reliable Missing Data Contingency Analysis with Predicate-Constraints

- Venue and year: arXiv 2004.04139v1 (2020).
- Authors (arXiv record): Xi Liang, Zechao Shang, Aaron J. Elmore, Sanjay Krishnan, Michael J. Franklin.
- Open access: https://arxiv.org/abs/2004.04139
- Code: no code link in the arXiv source, and a GitHub repository search returned 0 results on 2026-12-05. The method uses an integer program, which would need a free solver.
- Feasibility gate: not completed, because candidate 3 passed first.

## Chosen paper

Chosen paper: Combining Aggregation and Sampling (Nearly) Optimally for Approximate Query Processing (PASS), arXiv 2103.15994v1, SIGMOD 2021.

Why it won: it is the only one of the 4 candidates that passes the gate. Candidates 1 and 2 fail on unlicensed Python 2 code that does not match the papers' experiments. Candidate 3 has a fully specified algorithm, a public dataset for one of its three evaluation columns, and a primary result (median relative error of 2000 random SUM queries, 0.5% sample rate, 64 partitions; the full-benchmark table and the error-against-partitions figure) that fits on a CPU in minutes. The caveat travels with the choice: there is no author code, so every number we produce is a separately implemented reproduction on the NYC data only.
