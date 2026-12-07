# DAS against an exhaustive neuron-partition control

An independent study of "Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations" (Geiger, Wu, Potts, Icard and Goodman, arXiv 2303.02536v4); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## The question

In the paper, distributed alignment search (DAS) scores higher than two localist baselines on the hierarchical equality task, where the label is whether (w = x) equals (y = z). Both baselines search a narrow set of neuron alignments. This study uses a stronger control: the best of all 12,870 ways to split the 16 neurons of layer 1 into two groups of 8, one group per high-level variable. Does DAS still lead?

## Finding

Over 9 of 9 independently trained networks (seeds 1 to 9), DAS test IIA is higher than the best partition's test IIA by a mean of 0.079 (SD 0.059). The 90% t interval is 0.043 to 0.116, so the decision rule sealed before the run gives "supported". Each network is scored on 12,800 held-out counterfactual test examples.

The control beside it: the partition, chosen on a separate 12,800-example selection slice, has a mean test IIA of 0.785; DAS has 0.864. d is above 0 in 7 of 9 networks. In network 2 the two methods tie (d = -0.0002) and in network 8 the partition is ahead (d = -0.0145).

What did not hold: the protocol predicted that networks with more neuron-aligned DAS subspaces would show a smaller DAS lead; the observed Spearman rho is +0.417 over 9 networks. The spread of d is about twice the value assumed when the cohort was sized, so the interval is wider than planned (half-width 0.037 against 0.019).

## What was reproduced, extended and built

- Reproduced on one development network (seed 0, not in the cohort): DAS 0.952, 0.958 and 0.960 over 3 rotation seeds, Algorithm 1 localist alignment 0.837, brute-force neuron windows 0.704. Table 1 of the paper reports 1.00, 0.73 and 0.60, measured on training data with the best of 3 seeds. The order matches; both baselines score about 0.10 higher here, and the cause was not tested.
- Extended and measured: the exhaustive 8 plus 8 partition control on 9 networks, with a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- The site in website/ shows the paper's result next to this study's, with a bench that compares any two of the 9 networks from the stored 0/1 correctness strings and exports the comparison as JSON.

## Install and run

CPU only. Needs Python 3.11, uv and Node.js.

```
cd environment
uv sync --python 3.11 --frozen
.venv/bin/python -m pytest -q ../tests
cd ..
python3 -B validate/validate_extension.py results/extension --dry-run
python3 -B validate/compare_rerun.py results/extension results/rerun-extension results/receipts/rerun-extension.json.gz "$(mktemp -d)/rerun.json"
```

The validator prints `"passed": true` and the comparison prints `"matched": true`. The scripts import the toolkit module `prt` (seal checks, write-once outputs); environment/README.md says where they look for it.

Rerun the extension into a new directory (the two runs here took 1,043.5 s and 455.5 s):

```
python3 scripts/launch_extension.py results/<new-dir> <new-dir>.json.gz
```

Build and preview the site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves on 127.0.0.1 only. Set `SITE_BASE` to the path a host serves the site under before `npm run build`.

## Evidence labels

- actual local execution: the baseline, the extension run, concentration and the Spearman rho.
- separately implemented local validation: validate/validate_extension.py recomputed every test IIA, d, the interval and the decision from the 0/1 strings (180 of 180 checks; 16 of 16 planted corruptions rejected).
- clean rerun: the extension was run a second time in the same locked environment and matched with 0 differences. No new environment was built, so it is not a fresh reproduction.
- locally QA checked: the site, 40 of 40 checks on the fourth QA run.

## Limits

- One cell only: layer 1, 8 dimensions per variable, 16 units, Both Equality Relations.
- src/das_eq.py is a plain PyTorch reimplementation, not pyvene and not the authors' code.
- The control searches equal 8 plus 8 partitions that use all 16 neurons; smaller localist alignments were not searched.
- The paper's random-network control was not run on the cohort networks, so the DAS lead may partly reflect the rotation's extra fitting capacity.
- With 9 networks, the t interval assumes the per-network differences are roughly normal; 2 of them sit at or below 0.

## Licenses and credits

Our code and text: MIT (LICENSE). The paper is CC BY 4.0. pyvene (Apache-2.0) was read, not copied. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
