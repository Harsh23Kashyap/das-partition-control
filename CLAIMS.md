# Claims ledger

Every sentence and number meant for the site or the email, with its evidence label and the result fields behind it. claims.json holds the same entries in machine-readable form; pointers after # are JSON pointers into the named file, or a heading in a markdown file.

## C1

Over 9 of 9 independently trained networks, DAS test IIA is higher than the test IIA of the best 8 plus 8 neuron partition, chosen from all 12,870 partitions, by a mean of 0.079 (SD 0.059, SE 0.020).

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/mean_difference; results/extension/extension.json#/analysis/sd_difference; results/extension/extension.json#/analysis/se_difference; results/extension/extension.json#/analysis/included; results/extension-validation.json#/recomputed/mean_difference; results/rerun.json#/matched
- Display values: 9, 8, 12,870, 0.079, 0.059, 0.020

## C2

The 90% t interval is 0.043 to 0.116; its lower end, also the one-sided 95% lower bound, is above the 0.02 success margin fixed in PROTOCOL.md, so the sealed decision rule gives "supported".

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/ci90; results/extension/extension.json#/analysis/decision; results/extension-validation.json#/recomputed/ci90; results/extension-validation.json#/recomputed/decision; PROTOCOL.md#Analysis plan
- Display values: 90, 0.043, 0.116, 95, 0.02

## C3

The exhaustive partition, chosen on a separate 12,800-example selection slice, has a mean test IIA of 0.785 (per network 0.638 to 0.945); DAS has a mean of 0.864 (per network 0.801 to 0.955).

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/mean_partition_test_iia; results/extension/extension.json#/analysis/mean_das_test_iia; results/extension/extension.json#/per_network/6/partition_test_iia; results/extension/extension.json#/per_network/7/partition_test_iia; results/extension/extension.json#/per_network/6/das_test_iia; results/extension/extension.json#/per_network/4/das_test_iia
- Display values: 12,800, 0.785, 0.638, 0.945, 0.864, 0.801, 0.955

## C4

d is above 0 in 7 of 9 networks.

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/networks_with_positive_difference; results/extension-validation.json#/recomputed/networks_with_positive_difference
- Display values: 0, 7, 9

## C5

In network 2 the two methods tie: d = -0.0002, with 825 examples where only DAS is right and 827 where only the partition is right (exact McNemar p = 0.98).

- Label: clean rerun
- Evidence: results/extension/extension.json#/per_network/1/difference; results/extension/extension.json#/per_network/1/das_only_correct; results/extension/extension.json#/per_network/1/partition_only_correct; results/extension/extension.json#/per_network/1/mcnemar_p; results/extension-validation.json#/recomputed/per_network/2
- Display values: 2, -0.0002, 0.0002, 825, 827, 0.98

## C6

In network 8 the partition is ahead: d = -0.0145, 439 against 624 (p = 1.5e-08). These p-values are descriptive and are not adjusted for the 9 tests.

- Label: clean rerun
- Evidence: results/extension/extension.json#/per_network/7/difference; results/extension/extension.json#/per_network/7/das_only_correct; results/extension/extension.json#/per_network/7/partition_only_correct; results/extension/extension.json#/per_network/7/mcnemar_p; results/extension-validation.json#/recomputed/per_network/8
- Display values: 8, -0.0145, 0.0145, 439, 624, 1.5e-08, 1.5, 08, 9

## C7

On the same 9 networks, the paper's two localist baselines score 0.538 to 0.843 (Algorithm 1 rounding of the DAS rotation) and 0.568 to 0.783 (brute-force neuron windows); DAS and the exhaustive partition each score above both baselines in 9 of 9 networks.

- Label: clean rerun
- Evidence: results/extension/extension.json#/per_network/5/localist_algorithm1_test_iia; results/extension/extension.json#/per_network/4/localist_algorithm1_test_iia; results/extension/extension.json#/per_network/3/brute_force_test_iia; results/extension/extension.json#/per_network/7/brute_force_test_iia; results/extension/extension.json#/per_network; results/rerun.json#/compared
- Display values: 9, 0.538, 0.843, 1, 0.568, 0.783

## C8

The cohort size assumed a between-network SD of d of 0.03, which gives a planned 90% half-width of 0.019.

- Label: authored diagnostic
- Evidence: results/power-check.json#/assumed_sd_between_networks; results/power-check.json#/by_cohort_size/4/half_width_90
- Display values: 0.03, 90, 0.019

## C9

The observed SD of d is 0.059, so the 90% half-width is 0.037; the whole interval still lies above the 0.02 margin, and the size of the advantage is only known to within about 0.04 either way.

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/sd_difference; results/extension/extension.json#/analysis/ci90
- Display values: 0.059, 90, 0.037, 0.02, 0.04

## C10

9 of 9 networks are included (factual test accuracy 0.9945 to 0.9998 against the 0.99 floor), and every network has at least 1,063 discordant pairs against the floor of 50.

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/included; results/extension/extension.json#/per_network/6/factual_test_accuracy; results/extension/extension.json#/per_network/4/factual_test_accuracy; results/extension-validation.json#/recomputed/lowest_discordant_pairs; results/extension/extension.json#/analysis/networks_below_discordant_floor
- Display values: 9, 0.9945, 0.9998, 0.99, 1,063, 50

## C11

On the development network (seed 0, not in the cohort), DAS scores 0.952, 0.958 and 0.960 over 3 rotation seeds, Algorithm 1 localist alignment 0.837 and brute-force windows 0.704 on 12,800 examples, against 1.00, 0.73 and 0.60 in Table 1 of the paper, which reports training-data IIA with the best of 3 seeds.

- Label: actual local execution
- Evidence: results/baseline/baseline.json#/das/0/dev_iia; results/baseline/baseline.json#/das/1/dev_iia; results/baseline/baseline.json#/das/2/dev_iia; results/baseline/baseline.json#/localist_algorithm1/dev_iia; results/baseline/baseline.json#/brute_force_windows/chosen_on_selection/dev_iia; BASELINE_FIDELITY.md#Reported
- Display values: 0, 0.952, 0.958, 0.960, 3, 1, 0.837, 0.704, 12,800, 1.00, 0.73, 0.60

## C12

The order DAS above localist above brute force matches the paper; both baselines score higher than in the paper, by 0.107 and 0.104, just outside the 0.10 band recorded before the run, and the cause was not tested.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#Verdict; results/baseline/baseline.json#/localist_algorithm1/dev_iia; results/baseline/baseline.json#/brute_force_windows/chosen_on_selection/dev_iia
- Display values: 0.107, 0.104, 0.10

## C13

The protocol predicted a negative Spearman correlation between concentration and d; the observed rho is +0.417 over 9 networks, while mean concentration is 0.688, below the 0.90 threshold, where 1.0 means neuron-aligned.

- Label: actual local execution
- Evidence: results/extension/extension.json#/analysis/spearman_concentration_vs_difference; results/extension/extension.json#/analysis/mean_min_concentration; results/extension-validation.json#/recomputed/spearman_concentration_vs_difference; PROTOCOL.md#Hypothesis
- Display values: +0.417, 0.417, 9, 0.688, 0.90, 1.0

## C14

The cohort mean DAS test IIA, 0.864, is below the development network's 0.952 to 0.960 and the paper's Figure 6a mean, read by eye as about 0.95; the cause was not tested.

- Label: clean rerun
- Evidence: results/extension/extension.json#/analysis/mean_das_test_iia; results/baseline/baseline.json#/das/0/dev_iia; results/baseline/baseline.json#/das/2/dev_iia; BASELINE_FIDELITY.md#Reported
- Display values: 0.864, 0.952, 0.960, 6, 0.95

## C15

A separately written validator recomputed every test IIA, d, the interval and the decision from the stored 0/1 strings: 180 of 180 checks passed and 16 of 16 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests
- Display values: 0, 1, 180, 16

## C16

A clean rerun in the same locked environment matched with 0 differences (largest IIA difference 0.0; all 27 label and correctness strings identical); no new environment was built, so it is not a fresh reproduction.

- Label: clean rerun
- Evidence: results/rerun.json#/matched; results/rerun.json#/differences; results/rerun.json#/informational/max_abs_iia_difference; results/rerun.json#/informational/identical_bit_strings; results/rerun.json#/environment
- Display values: 0, 0.0, 27

## C17

The study covers one cell (layer 1, 8 dimensions per variable, 16 units, Both Equality Relations), uses a plain PyTorch reimplementation rather than pyvene or the authors' code, and searches only 8 plus 8 partitions that use all 16 neurons.

- Label: locally frozen
- Evidence: PROTOCOL.md#Question; PROTOCOL.md#Control; results/freeze.json; BASELINE_FIDELITY.md#Ours
- Display values: 1, 8, 16

## C18

Not run: a rerun from a freshly built environment, a comparison with pyvene on the same inputs, the paper's random-network control on the cohort networks, and layers 2 and 3, other subspace sizes, the 32-unit network and the MoNLI experiment.

- Label: unrun
- Evidence: results/rerun.json#/environment; PROTOCOL.md#Unrun
- Display values: 2, 3, 32

## C19

On the paper's 16-unit hierarchical equality networks at layer 1, the best of all 12,870 equal 8 plus 8 neuron partitions beats the paper's two localist baselines in 9 of 9 networks, yet DAS still leads it by a mean of 0.079 test IIA (90% interval 0.043 to 0.116), and in 2 of the 9 networks a neuron partition matches or beats DAS.

- Label: clean rerun
- Evidence: results/extension/extension.json#/per_network; results/extension/extension.json#/analysis/mean_difference; results/extension/extension.json#/analysis/ci90; results/extension/extension.json#/analysis/networks_with_positive_difference; results/rerun.json#/matched
- Display values: 16, 1, 12,870, 8, 9, 0.079, 90, 0.043, 0.116, 2

## C20

DAS fits a 256-parameter rotation on 1,280,000 counterfactual training examples, while the control picks one of 12,870 discrete partitions.

- Label: locally frozen
- Evidence: PROTOCOL.md#Methods; results/extension/extension.json#/config/das/n; GAP.md#Reproducible here
- Display values: 256, 1,280,000, 12,870

## C21

The paper reports that DAS stays at 0.50 on a frozen untrained network (Section 4.4); that control was not run on these 9 networks.

- Label: unrun
- Evidence: GAP.md#Demonstrated; results/extension/extension.json#/config
- Display values: 0.50, 4.4, 9

## C22

The protocol predicted that networks with more neuron-aligned DAS subspaces would show a smaller DAS lead, and the observed Spearman rho was +0.417 instead of negative, so the result shows that DAS finds better 8-dimensional alignments on average, not why.

- Label: actual local execution
- Evidence: PROTOCOL.md#Secondary measures; results/extension/extension.json#/analysis/spearman_concentration_vs_difference; results/extension-validation.json#/recomputed/spearman_concentration_vs_difference
- Display values: +0.417, 0.417, 8
