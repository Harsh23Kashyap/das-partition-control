# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the baseline ran. Verdict was added after.

## Reported

Source: arXiv 2303.02536v4, Table 1 (tables/eq-results.tex), Figure 6a (figures/ExperimentResults/d-IIT-16-oracle.png) and the saved outputs of the pyvene notebook tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb at commit 9e333904.

Cell: hierarchical equality, Both Equality Relations, 16 units per layer, layer 1, k = 8 dimensions per variable.

| Quantity | Reported | Where |
|---|---|---|
| DAS IIA, training data, best of 3 rotation seeds | 1.00 | Table 1 |
| DAS test IIA mean at epoch 10 | about 0.95 (read by eye) | Figure 6a |
| DAS test IIA, one run | 0.97 on 12,800 examples | notebook output |
| Brute-force search IIA, layer 1 | 0.60 | Table 1 |
| Localist alignment IIA, layer 1 | 0.73 | Table 1 |
| Network task accuracy | 100% train and held-out test | Section 4.1 |

Reported ordering: DAS > localist > brute force.

The authors release no checkpoints or per-example outputs, so a replay without training is not possible. The baseline below retrains at the notebook's scale on a development slice.

## Ours

- Code: plain PyTorch reimplementation in src/das_eq.py, run by scripts/run_baseline.py. The rotation intervention follows pyvene's RotatedSpaceIntervention: hidden state times an orthogonal 16 by 16 matrix (torch.nn.utils.parametrizations.orthogonal, orthogonal init), rotated dimensions 0 to 7 taken from the V1 source and 8 to 15 from the V2 source, then multiplied by the transpose. One rotation is shared by both variables, as in the notebook.
- Network: 3 linear layers of 16 units with ReLU and a linear 2-way head, cross entropy, Adam at 0.001, 1,048,576 factual examples, batch 1024, 3 epochs (the notebook's settings). The notebook builds the model with pyvene's MLP classes and trains with the Hugging Face Trainer; ours is a hand-written loop, so layer details such as the head bias may differ.
- Data: the notebook's samplers, vectorised. Base inputs take one of 4 equally likely patterns; each source fixes its variable to a sampled value through 2 equally likely patterns; the intervention is on V1, V2 or both with probability 1/3 each. The notebook groups each batch by intervention type; ours mixes types within a batch.
- DAS training: 1,280,000 counterfactual examples, batch 6400, 10 epochs, Adam at 0.001, rotation seeds 0, 1 and 2 (the notebook's scale; the paper used 640,000 examples).
- Brute-force search: our reading of Appendix A.3 for one layer: every pair of disjoint contiguous neuron windows of equal size 1, 2, 4 or 8 (Table 1 gives one brute-force value per layer, not per k).
- Localist alignment: Algorithm 1 of Appendix A.4 applied to the best DAS rotation, then evaluated as a rotation.
- Slices (network seed 0 only): IIA is measured on a development slice of 12,800 held-out counterfactual examples (seed 40,000); training-data IIA on the first 12,800 DAS training examples; factual accuracy on 10,000 examples (seed 50,000). A separate selection slice of 2,000 examples (seed 30,000) picks windows and partitions.
- Both reported baselines pick their best alignment on the same data they report. We report that number ("best on dev") and also the alignment chosen on the selection slice.
- Pilot only: the exhaustive 8 plus 8 neuron-partition control from IDEAS.md is computed on this development network for the discriminating-power check. It is not the sealed experiment.
- CPU, 4 threads, torch 2.15.0, Python 3.11.15.

## Tolerance

Stated before running.

1. Network: factual test accuracy at least 0.99.
2. DAS: best-seed development IIA at least 0.90, and best-seed training-data IIA at least 0.95.
3. Ordering, required: DAS (best seed, development slice) exceeds both the localist alignment and brute force by at least 0.10 each.
4. Ordering, recorded: localist above brute force, as reported (0.73 against 0.60). Each baseline value is also compared with the paper within plus or minus 0.10.

Verdict rule: items 1 to 3 met is "within tolerance". If item 4 fails while 1 to 3 hold, the verdict is "within tolerance on the DAS ordering; baseline order not reproduced", and the discrepancy is recorded. Any of items 1 to 3 failing is a discrepancy that blocks the seal until it is explained.

## Verdict

Run on 2026-12-02 (actual local execution, development slice, network seed 0): scripts/run_baseline.py through `prt heavy`, return code 0, 79.4 s wall time, receipt results/receipts/baseline.json.gz, outputs results/baseline/baseline.json and progress.jsonl.

| Item | Tolerance | Ours | Met |
|---|---|---|---|
| 1. Factual test accuracy | at least 0.99 | 0.9997 on 10,000 | yes |
| 2. DAS development IIA, best of 3 seeds | at least 0.90 | 0.960 on 12,800 (seeds: 0.952, 0.958, 0.960; mean 0.957) | yes |
| 2. DAS training-data IIA, best seed | at least 0.95 | 0.960 on 12,800 training examples (paper 1.00) | yes |
| 3. DAS minus localist (Algorithm 1) | at least 0.10 | 0.960 minus 0.837 = 0.123 | yes |
| 3. DAS minus brute force | at least 0.10 | 0.960 minus 0.704 = 0.256 | yes |
| 4. Localist above brute force | recorded | 0.837 above 0.704 | yes |
| 4. Localist within 0.10 of 0.73 | recorded | 0.837, 0.107 above | no |
| 4. Brute force within 0.10 of 0.60 | recorded | 0.704, 0.104 above | no |

Verdict: within tolerance on the DAS ordering (items 1 to 3). The reported order DAS > localist > brute force is reproduced. Discrepancy recorded: both baselines score higher than in the paper, by 0.107 and 0.104, just outside the 0.10 band of item 4. The cause was not tested; candidates are our own network and training loop, our reading of the window search, and the paper reporting training-data values for its own network. Our DAS development IIA (0.957 mean over seeds) sits within 0.01 of the Figure 6a mean read by eye (about 0.95) and 0.01 below the notebook's 0.97.

The brute-force best is the plain split (neurons 0 to 7 for V1, 8 to 15 for V2) whether chosen on the selection slice or on the development slice.

Pilot of the extension control on the same network: the exhaustive 8 plus 8 partition chosen on the 2,000-example selection slice reaches 0.907 on the development slice (the same partition is also the best of all 12,870 on that slice). DAS minus partition is 0.053 (923 examples where only DAS is right, 244 where only the partition is right, of 12,800). This pilot changed the design; see results/exposure-ledger.md and results/power-check.json.
