# Environment

CPU only. Needs Python 3.11 and uv.

```
cd environment
uv sync --python 3.11 --frozen
.venv/bin/python -m pytest -q ../tests
```

`--frozen` installs exactly what uv.lock lists. The scripts import the toolkit module `prt` (seal checks, write-once outputs). They look for it at `../../toolkit` relative to the package; set `PRT_TOOLKIT=/path/to/toolkit` if the package lives elsewhere.

Runs, from the package root:

```
environment/.venv/bin/python scripts/run_baseline.py results/<new-dir>
environment/.venv/bin/python scripts/run_extension.py results/extension
```

run_extension.py refuses to start unless results/freeze.json matches the sealed files, and both runners refuse to write into a non-empty output directory.
