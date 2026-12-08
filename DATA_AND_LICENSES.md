# Data and licenses

| Item | Source | License or terms | In this package |
|---|---|---|---|
| PASS paper, arXiv 2103.15994v1 | https://arxiv.org/abs/2103.15994 | arXiv non-exclusive distribution licence (not re-read) | Cited only; the PDF stays out of the public files |
| NYC TLC yellow taxi trips, January 2019 | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet (sha256 3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d, 7,696,617 rows) | NYC TLC terms of use: unrun, the page did not load for a script | Not included (110 MB); downloaded into a shared cache. results/ and website/public/data.json hold derived per-query values only |
| ActiveClean and AlphaClean repositories | https://github.com/sjyk/activeclean, https://github.com/sjyk/alphaclean | No LICENSE file | Not included; read during selection only |
| Our code (src, scripts, tests, validate, website source) | this study | MIT (LICENSE) | Included |

Python dependencies (numpy 2.2.6, pandas 2.3.3, pyarrow 21.0.0, pytest 8.4.2) are pinned in environment/uv.lock and keep their own licenses; none of their code is copied here.
