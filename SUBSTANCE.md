# Substance

## What an expert learns

On the paper's 16-unit hierarchical equality networks at layer 1, the best of all 12,870 equal 8 plus 8 neuron partitions beats the paper's two localist baselines in 9 of 9 networks, yet DAS still leads it by a mean of 0.079 test IIA (90% interval 0.043 to 0.116), and in 2 of the 9 networks a neuron partition matches or beats DAS.

## Strongest objection

DAS fits a 256-parameter rotation on 1,280,000 counterfactual training examples, while the control picks one of 12,870 discrete partitions. A test-IIA lead can come from that extra fitting capacity rather than from how the network encodes V1 and V2. The held-out test slice rules out overfitting to particular examples but not this. The paper answers the capacity concern with a frozen untrained network, where DAS stays at 0.50 (Section 4.4); that control was not run on these 9 networks. The mechanism check did not help either: the protocol predicted that networks with more neuron-aligned DAS subspaces would show a smaller DAS lead, and the observed Spearman rho was +0.417 instead of negative. So the result shows that DAS finds better 8-dimensional alignments on average, not why.

## Auditor verdict

Accept. The control is real and strong: an exhaustive search over all 12,870 equal splits beats both of the paper's neuron baselines in 9 of 9 networks, so the DAS lead of 0.079 is measured against a harder baseline than the paper used. The sealed rule in PROTOCOL.md is "supported if L > 0.02", and L = 0.043 over 9 of 9 included networks. The planned 0.019 half-width is a sample-size estimate under an assumed SD of 0.03, not a decision condition, so "supported" stands; the observed half-width of 0.037 is stated beside it (C9). A separate validator recomputed the result (180 of 180 checks) and a clean rerun matched with 0 differences. What keeps it from being more than a careful control: the capacity objection above is open, because the untrained-network control was not run on these networks, and the mechanism prediction failed (rho +0.417).
