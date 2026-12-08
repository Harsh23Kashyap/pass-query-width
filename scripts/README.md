# scripts

- `run_baseline.py`: development-slice baseline (US, ST, PASS on 400 wide queries).
- `run_extension.py`: the sealed runner for the query-width cohort (3 bins x 400 queries x 3 synopsis seeds), writes results/extension/.
- `analyze_extension.py`: ratios and bootstrap intervals per the PROTOCOL.md analysis plan, writes results/extension-analysis.json.
- `rerun_extension.py`: runs the sealed runner unchanged into results/rerun-1/ (or --out-dir DIR), passing the parquet path from STUDY_DATA or ../../cache to the sealed loader.
