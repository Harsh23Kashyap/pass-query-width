# Environment

On a fresh machine with uv installed:

```
cd environment
uv sync --python 3.12 --frozen
```

Download the data into the shared cache path that src/pass1d.py reads (DATA), then check the hash:

```
mkdir -p ../../../cache/datasets/nyc-tlc-yellow-2019-01
curl -o ../../../cache/datasets/nyc-tlc-yellow-2019-01/yellow_tripdata_2019-01.parquet https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet
shasum -a 256 ../../../cache/datasets/nyc-tlc-yellow-2019-01/yellow_tripdata_2019-01.parquet
```

Expected: 3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d. On another machine, edit DATA in src/pass1d.py to the new path (this breaks the seal, so record it as an amendment).

Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
