# src

`das_eq.py`: the whole pipeline in plain PyTorch. It generates hierarchical equality examples, trains the 3-layer, 16-unit ReLU network, fits the DAS rotation, runs the exhaustive 8 plus 8 neuron-partition search, the Algorithm 1 localist alignment and the brute-force window baseline, and scores interchange interventions.

It is a sealed file (results/freeze.json). It is imported by scripts/run_baseline.py, scripts/run_extension.py and tests/test_das_eq.py; nothing here runs on its own. Run the tests from environment/: `.venv/bin/python -m pytest -q ../tests`.
