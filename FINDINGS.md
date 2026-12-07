# Findings: distributed alignment search against an exhaustive neuron-partition control

Paper: Geiger, Wu, Potts, Icard and Goodman, "Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations", arXiv 2303.02536v4. Cell: hierarchical equality, high-level model Both Equality Relations, 3-layer ReLU MLP with 16 units per layer, layer 1, 8 dimensions per variable. Unless a line says otherwise, every number is interchange intervention accuracy (IIA) on 12,800 held-out counterfactual test examples per network.

## Primary result

Labels: actual local execution, separately implemented local validation, clean rerun.

Over 9 of 9 independently trained networks (seeds 1 to 9), DAS test IIA is higher than the test IIA of the best 8 plus 8 neuron partition, chosen from all 12,870 partitions, by a mean of 0.079 (SD 0.059, SE 0.020). The 90% t interval is 0.043 to 0.116. Its lower end, which is also the one-sided 95% lower bound, is above the 0.02 success margin fixed in PROTOCOL.md, so the sealed decision rule gives "supported".

The control, side by side: the exhaustive partition, chosen on a separate 12,800-example selection slice, has a mean test IIA of 0.785 (per network 0.638 to 0.945). DAS has a mean of 0.864 (per network 0.801 to 0.955).

Per network, d is above 0 in 7 of 9 networks. In network 2 the two methods tie: d = -0.0002, with 825 examples where only DAS is right and 827 where only the partition is right (exact McNemar p = 0.98). In network 8 the partition is ahead: d = -0.0145, 439 against 624 (p = 1.5e-08). These p-values are descriptive and are not adjusted for the 9 tests.

On the same 9 networks, the paper's two localist baselines score 0.538 to 0.843 (Algorithm 1 rounding of the DAS rotation) and 0.568 to 0.783 (brute-force neuron windows). DAS and the exhaustive partition each score above both baselines in 9 of 9 networks.

Precision. The cohort size assumed a between-network SD of d of 0.03, which gives a planned 90% half-width of 0.019 (results/power-check.json). The observed SD is 0.059, so the half-width is 0.037. Both floors in the protocol hold: 9 of 9 networks are included (factual test accuracy 0.9945 to 0.9998 against the 0.99 floor), and every network has at least 1,063 discordant pairs against the floor of 50. The whole interval lies above the 0.02 margin, so the decision holds, but the size of the advantage is only known to within about 0.04 either way.

## Baseline on the development network

Network seed 0 is not in the cohort. Factual test accuracy is 0.9997 on 10,000 examples. DAS scores 0.952, 0.958 and 0.960 over 3 rotation seeds, Algorithm 1 localist alignment scores 0.837 and brute-force windows score 0.704, each on a 12,800-example development slice. Table 1 of the paper reports 1.00, 0.73 and 0.60 for the same three methods, measured on training data with the best of 3 seeds. The order DAS above localist above brute force matches the paper. Both baselines score higher than in the paper, by 0.107 and 0.104, just outside the 0.10 band recorded in BASELINE_FIDELITY.md. The cause was not tested. The pilot exhaustive partition on this network scores 0.907, a pilot d of 0.053.

## What failed or did not match

- Mechanism prediction. The protocol predicted a negative Spearman correlation between concentration (the share of the DAS subspace's squared mass on its best 8 neurons) and d. The observed rho is +0.417 over 9 networks. The concentration check passes as specified: mean concentration is 0.688, below 0.90, where 1.0 means neuron-aligned. So the DAS subspaces do not line up with neurons, but networks with more neuron-aligned DAS subspaces did not show a smaller DAS advantage.
- Spread assumption. The SD of d is 0.059, about twice the 0.03 assumed when sizing the cohort.
- DAS level. The cohort mean DAS test IIA, 0.864, is below the development network's 0.952 to 0.960 and the paper's Figure 6a mean, read by eye as about 0.95. The cause was not tested.
- In 2 of 9 networks (2 and 8) a neuron partition matches or beats DAS.

## Limits

- One cell only: layer 1, 8 dimensions per variable, 16 units, Both Equality Relations.
- The pipeline is a plain PyTorch reimplementation (src/das_eq.py), not pyvene and not the authors' original code. Its network training loop differs from the pyvene notebook's: a hand-written loop, intervention types mixed within a batch, and possibly a different head bias.
- The control searches equal 8 plus 8 partitions that use all 16 neurons. Localist alignments of other sizes, such as fewer neurons per variable with the rest left alone, were not searched.
- The validator recomputed every test IIA, d, the interval and the decision from the stored 0/1 strings: 180 of 180 checks passed and 16 of 16 planted corruptions were rejected. It did not check that the chosen rotation and partition are the best on the selection slice, because selection-slice correctness is not stored. The clean rerun repeated the search and chose the same rotation seeds and partitions.
- The clean rerun reused the locked environment in environment/.venv and built no new environment. It matched with 0 differences (largest IIA difference 0.0; all 27 label and correctness strings identical), so it counts as a clean rerun, not a fresh reproduction.
- With 9 networks, the t interval relies on the 9 per-network differences being roughly normal. Two of them sit at or below 0.

## Unrun

- A rerun from a freshly built environment: run `uv sync --frozen` in environment/ into a new virtual environment, then run scripts/launch_extension.py with that interpreter. The launcher hard-codes environment/.venv/bin/python, so this needs a new launcher.
- A comparison of src/das_eq.py with pyvene on the same inputs. pyvene was not installed.
- The paper's random-network control (Section 4.4, DAS at 0.50 on an untrained network) on the cohort networks.
- Layers 2 and 3, other subspace sizes, the 32-unit network and the MoNLI experiment. None of these are in the protocol.
