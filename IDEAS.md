# Ideas

## Candidates

1. Exhaustive localist control (chosen). At layer 1 of the 16-unit network with 8 dimensions per variable, evaluate all 12,870 ways to assign 8 neurons to V1 and the other 8 to V2, pick the best on a selection slice, and compare its test IIA with DAS on the same test examples, network by network.
2. Network-seed spread. Train several networks from independent seeds and report DAS test IIA as a mean with an interval, instead of the best of 3 rotation seeds on training data for one network.
3. Data efficiency. Find the smallest counterfactual training set at which DAS still beats the exhaustive localist control.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, arXiv 2303.02536v4: its Appendix A.3 brute-force baseline covers sliding windows only, and its Appendix B calls exhaustive search intractable in general without running it at 16 units. The pyvene paper (arXiv 2403.07809) was seen during selection and not read beyond its metadata. No claim of novelty is made.

## Chosen hypothesis

Candidate 1. At layer 1, 8 dimensions per variable, Both Equality Relations: DAS test IIA exceeds the test IIA of the best exhaustive 8 plus 8 neuron partition by at least the margin fixed in PROTOCOL.md, averaged over independently trained networks.

Mechanism: if V1 and V2 are encoded along directions that mix neurons, every neuron partition carries parts of both variables, so swapping one block from a source input also changes the other variable and the counterfactual output goes wrong. A rotation can separate the two subspaces; a neuron partition cannot.

Mechanism check: the concentration of each learned DAS subspace on its best 8 neurons (the share of the subspace's squared mass on those neurons; 1.0 means neuron-aligned, 0.5 is the expected share for a random 8-dimensional subspace). The mechanism predicts concentration well below 1.0 whenever DAS wins.

Outcomes that can be told apart:
- DAS wins by the margin and concentration is low: supports the distributed reading.
- Difference inside the equivalence margin: the Table 1 gap is a search artifact at this size.
- DAS wins but concentration is near 1.0: the win is not explained by distributed encoding (for example, the neuron search overfits the selection slice).
