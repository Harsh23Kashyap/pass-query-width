# validate

- `validate_extension.py`: independent check of results/extension/ using numpy and pyarrow only, with its own prefix-sum truth over the parquet and 7 planted corruptions. Writes results/extension-validation.json, or DIR/extension-validation.json with --out-dir DIR. Parquet from STUDY_DATA, else ../../cache relative to the package.
- `compare_rerun.py`: compares results/rerun-1/ with the first run field by field, writes results/rerun.json (--rerun-dir and --out-dir choose other folders).
