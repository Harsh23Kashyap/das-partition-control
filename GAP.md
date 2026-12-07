# Gap: distributed alignment search on hierarchical equality

Paper: Geiger, Wu, Potts, Icard, Goodman, "Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations", arXiv 2303.02536v4.

## Demonstrated

- Task: inputs (w, x, y, z), four vectors in [-1, 1]^4 rounded to 2 decimals; the label is (w = x) = (y = z). The network is a 3-layer ReLU MLP with 16 units per layer, trained to 100% train and held-out test accuracy (Sections 4.1 and A.1).
- High-level model "Both Equality Relations": V1 = (w = x), V2 = (y = z), output = (V1 = V2).
- Table 1, layer 1, 8 dimensions per variable: distributed alignment search (DAS) reaches interchange intervention accuracy (IIA) 1.00, against 0.60 for brute-force search and 0.73 for the closest localist alignment. These are training-data IIA values, best of 3 rotation seeds, one frozen network per setting.
- Figure 6a: test IIA means of about 0.95 at epoch 10 for the same cell, read by eye. The released pyvene notebook reports 0.97 on 12,800 test examples.
- Section 4.4: on a frozen untrained network of the same size, DAS stays at 0.50.
- Assumption stated in the Common Questions appendix: each variable sits in a linear subspace, because the learned map is orthogonal.

## Reproducible here

- The whole hierarchical equality experiment runs on this CPU laptop at the paper's scale: 16 units per layer, a 16 by 16 rotation with 256 parameters, and data drawn from seeds on the fly.
- The pipeline is a plain PyTorch reimplementation of the setup in Sections 4.1, 4.2 and A.1 and of the rotation intervention in pyvene's RotatedSpaceIntervention (Apache-2.0, commit 9e333904). The notebook's dependency stack (pyvene, transformers, datasets) is not installed.
- Not reproducible here and out of scope: the MoNLI experiment in Section 5, which needs a BERT model fine-tuned on MultiNLI.

## Weakness

1. The two baselines behind "distributed beats localist" are narrow searches. Brute-force search uses contiguous windows of neurons (Appendix A.3); at 8 dimensions per variable in a 16-unit layer that allows 2 disjoint window pairs, out of 12,870 ways to split the layer into two 8-neuron sets. The localist alignment is a greedy rounding of the learned rotation (Algorithm 1), not a search. A gap of 1.00 against 0.73 therefore does not show that no neuron-aligned alignment of the same size works.
2. Table 1 gives the best of 3 rotation seeds on training data, with no spread and one network per setting.
3. Both baselines report the best IIA on the same examples used to pick the alignment, so selection and evaluation share data.

## Prior work

- The paper itself: Appendix A.3 restricts brute-force search to sliding windows, and Appendix B states that exhaustive search over C(n, m) neuron sets is intractable in general. At n = 16 and m = 8, C(16, 8) = 12,870, which is tractable on a laptop. The paper does not run that search.
- Later work was not searched (quick depth). The pyvene paper (arXiv 2403.07809) was seen during selection; only its metadata was read.

## Outcomes

- Useful: across independently trained networks, DAS test IIA beats the best exhaustive 8 plus 8 neuron partition, chosen on a separate selection slice, by at least the margin fixed in PROTOCOL.md. The distributed reading then survives the strongest localist control of the same size.
- Tie: the difference sits inside the equivalence margin. The Table 1 gap would then come from the narrow baselines, not from distributed encoding.
- Failure: the baseline does not reproduce the paper's ordering on the development slice, or the interval on the difference spans both the tie margin and the success margin (inconclusive).
