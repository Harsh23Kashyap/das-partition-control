# Protocol: does distributed alignment search beat an exhaustive neuron-partition control?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 before any evaluation-cohort network was trained. Sealed with `python3 -m prt seal` over this file, the runner, the library, the tests and the lockfile (results/freeze.json). Development-slice exposure is listed in results/exposure-ledger.md.

## Question

In the hierarchical equality experiment of arXiv 2303.02536v4 (16 units, layer 1, 8 dimensions per variable, Both Equality Relations), how much of the reported advantage of DAS over localist alignments remains when the localist control is an exhaustive search over every 8 plus 8 neuron partition of the layer, instead of the paper's sliding windows and greedy rounding?

## Hypothesis

DAS test IIA exceeds the test IIA of the best exhaustive neuron partition by more than 0.02, averaged over independently trained networks.

Mechanism: V1 and V2 are encoded along directions that mix neurons, so any neuron partition swaps part of the other variable along with its own; a learned rotation can separate the two subspaces.

Mechanism check: the share of the chosen DAS subspace's squared mass on its best 8 neurons ("concentration"; 1.0 is neuron-aligned, about 0.5 for a random 8-dimensional subspace) averages below 0.90 across networks. At k = 8 of 16 the V1 and V2 concentrations are equal by construction (complementary subspaces of one orthogonal matrix), so it is one number per network. On the development network it was 0.72 for the chosen rotation.

## Data

Synthetic, drawn by src/das_eq.py from seeded torch generators, following the pyvene notebook's samplers: four vectors in [-1, 1]^4 rounded to 2 decimals, base inputs from 4 equally likely patterns, sources that fix V1 or V2 to a sampled truth value, interventions on V1, V2 or both with probability 1/3 each. For network seed s: network training data seed 10,000 + s (1,048,576 examples), DAS training data seed 20,000 + s (1,280,000), selection slice seed 30,000 + s (12,800), test slice seed 40,000 + s (12,800), factual test seed 50,000 + s (10,000).

## Evaluation cohort

Network seeds 1 to 9, run in order. A network is included if its factual test accuracy is at least 0.99. If any of the 9 is excluded, replacement seeds 10 and then 11 are run until 9 are included. The development slice (network seed 0 and data seeds 10,000 to 50,000) is not part of the cohort. Cohort size 9 is the smallest that clears the precision floor in results/power-check.json.

## Methods

Per network, in scripts/run_extension.py:

1. Train the 3-layer ReLU MLP (16 units, 2-way head) with Adam at 0.001, batch 1024, 3 epochs.
2. Train DAS at layer 1 with rotation seeds 0, 1 and 2: one shared orthogonal 16 by 16 rotation, rotated dimensions 0 to 7 for V1 and 8 to 15 for V2, cross entropy on counterfactual labels, Adam at 0.001, batch 6400, 10 epochs, the network frozen. The rotation with the highest selection-slice IIA is chosen.
3. Control: score all 12,870 partitions on the selection slice and choose the best.
4. Score the chosen rotation and the chosen partition on the same 12,800 test examples.

IIA is the fraction of test examples where the intervened network's output equals the high-level model's counterfactual output (paper Section 3.6).

## Control

Exhaustive localist alignment of the same size: every way to assign 8 of the 16 layer-1 neurons to V1 and the other 8 to V2. It uses the same frozen network, layer and subspace sizes as DAS, and is chosen on a 12,800-example selection slice from the DAS training distribution, the same slice that picks the DAS rotation seed. Within localist alignments of this size it is the strongest possible: no neuron-aligned 8 plus 8 alignment scores higher on the selection slice.

## Primary endpoint

Mean over included networks of d = IIA(DAS, test) minus IIA(partition, test). Numerical target: one-sided 95% lower bound above 0.02. Development pilot: d = 0.053.

## Analysis plan

- Independent unit: the trained network. Test examples are paired within a network (both methods score the same 12,800 examples), and the network is the cluster; inference uses one d per network.
- Method: t interval on the 9 per-network differences. Two-sided 90% interval [L, U]; L is also the one-sided 95% lower bound (t = 1.860, 8 degrees of freedom).
- Decision, applied in this order: supported if L > 0.02; tie if -0.02 < L and U < 0.02; contradicted if U < 0; otherwise inconclusive. Fewer than 9 included networks after both replacements: inconclusive.
- Minimum detectable effect and sample size: with an assumed between-network SD of d of 0.03 (not measured; one development network gives no between-network spread) plus the measured within-network SE of 0.0026, 9 networks give a 90% half-width of 0.019 (results/power-check.json). The design detects d of about 0.04 or more as supported, and resolves a true difference of 0 as a tie only if the observed SD is below about 0.03.
- Discordant-pair floor: within each network, at least 50 test examples where exactly one method is right; networks below it are counted and reported. A per-network exact McNemar p-value is reported as a secondary measure.
- Equivalence margin for a tie: 0.02 IIA.
- Seeds: listed in Data and Methods; nothing else is random.
- Inconclusive: any outcome outside the three named decisions, or a crash that leaves fewer than 9 included networks.

## Secondary measures

Per network and averaged: DAS test IIA (chosen seed and each of the 3 seeds), partition test IIA, the paper's localist alignment (Algorithm 1 on the chosen rotation) and brute-force windows (chosen on the selection slice) on the test slice, concentration, overlap of the DAS top-8 V1 neurons with the partition's V1 set, McNemar p-values, count of networks with d > 0, Spearman correlation between concentration and d (the mechanism predicts it is negative), seconds per network.

## Costs

Measured on the development network: 79.4 s wall time for one network with 3 rotation seeds and a full partition search. Estimate for the extension: 9 networks at about 75 s, about 11 minutes; with both replacements about 14 minutes. CPU only, 4 threads, run through `prt heavy`. Disk: under 2 MB of JSON.

## Rerun tolerance

A clean rerun from a fresh environment (`uv sync --frozen`) must give, per network, every IIA within 0.002 and the same chosen rotation seed and partition; the mean difference within 0.002; and the same decision. Timings are excluded.

## Failure handling

- The runner exits before any work if results/freeze.json is missing or any sealed file changed, and refuses to write into a non-empty output directory.
- Each network's record is written to results/extension/network-<seed>.json as it finishes, with progress in progress.jsonl; a crash keeps everything written so far.
- Any fix after a failure is described in AMENDMENT-<n>.md and run into a new output directory; the failed run and its logs are kept.
- A network excluded by the accuracy rule is reported with its accuracy and is never dropped silently.

## Validation scope

Each network file keeps the test labels and the per-example correctness of DAS and of the chosen partition as 0/1 strings, so a separate validator can recompute every test IIA, d, the interval and the decision without importing src/das_eq.py or the runner. The validator does not retrain networks or redo the 12,870-partition search; whether the chosen partition is the best on the selection slice is checked only by the clean rerun.

## Unrun

- The extension (scripts/run_extension.py) on network seeds 1 to 11: not run.
- The clean rerun of the extension: not run.
- The independent validator: not written, not run.
- Between-network SD of d: assumed at 0.03, not measured.
- Layers 2 and 3, other k values, the 32-unit network and the MoNLI experiment: not in this protocol.
