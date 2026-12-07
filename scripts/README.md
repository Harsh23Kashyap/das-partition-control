# scripts

Run from the package folder with the interpreter built in environment/.

- `run_baseline.py <out_dir>`: the development-network baseline (seed 0). Writes baseline.json and the network weights; refuses a non-empty output directory.
- `power_check.py`: the cohort-size calculation behind results/power-check.json (sealed).
- `run_extension.py <out_dir>`: the sealed extension on networks 1 to 9. Refuses to start unless results/freeze.json matches the sealed files.
- `launch_extension.py <out_dir> <receipt_name>`: calls run_extension.py once through `prt.integrity.run_with_receipt` with credential-named environment variables removed and writes the receipt to results/receipts/. It always uses environment/.venv/bin/python.

Example: `python3 scripts/launch_extension.py results/<new-dir> <new-dir>.json.gz`. The two runs here took 1,043.5 s and 455.5 s.
