# validate

Standard library only; neither file imports src/das_eq.py or the runners.

- `validate_extension.py [run_dir] [out_json | --dry-run]`: recomputes every test IIA, d, discordant count, McNemar p, the mean, SD, t interval, decision and Spearman rho from the 0/1 strings in `<run_dir>/network-*.json`, using constants parsed from PROTOCOL.md, and checks the seal, receipt and file hashes. It also plants 16 corruptions and expects each to be rejected. `python3 -B validate/validate_extension.py results/extension --dry-run` prints `"passed": true` with 180 checks.
- `compare_rerun.py <first_run_dir> <rerun_dir> <rerun_receipt> <out_json>`: compares a rerun with the first run under the PROTOCOL.md tolerances. `python3 -B validate/compare_rerun.py results/extension results/rerun-extension results/receipts/rerun-extension.json.gz "$(mktemp -d)/rerun.json"` prints `"matched": true`.
