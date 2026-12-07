# Exposure ledger

What was generated or seen before the protocol seal, so the sealed run can be judged against it.

| Date | What was run | Seeds touched | What was seen | Design effect |
|---|---|---|---|---|
| 2026-12-02 | Smoke test of src/das_eq.py at tiny sizes (direct, a few seconds) | network init 0; data seeds 1, 2, 4, 9 | orthogonality error 2.4e-7, 12,870 partitions, 514 window pairs, an under-trained network (64 steps) at 0.53 accuracy | none |
| 2026-12-02 | tests/test_das_eq.py (11 tests) | untrained networks with init seeds 0 and 1; data seeds 1 to 8 | identities only (rotation equals neuron swap, Algorithm 1 gives a signed permutation, runner refusals); no endpoint value | none |
| 2026-12-02 | scripts/run_baseline.py, development slice | network 0; data seeds 10,000, 20,000, 30,000, 40,000, 50,000; rotation seeds 0, 1, 2 | every number in results/baseline/baseline.json, including the pilot endpoint: DAS minus exhaustive partition = 0.053 on 12,800 examples | yes, below |
| 2026-12-02 | scripts/power_check.py | none (reads baseline.json) | half-widths by cohort size under an assumed between-network SD of 0.03 | cohort size 9 |

Design before the pilot was read (draft runner): 5 networks, success margin 0.05, equivalence margin 0.03, selection slice of 2,000 examples.

Design after the pilot, now sealed: 9 networks plus up to 2 replacements, success margin 0.02, equivalence margin 0.02, selection slice of 12,800 examples. Reason: with a pilot difference of 0.053, a 0.05 success margin could only end inconclusive, and a cohort of 5 gives a 90% half-width of 0.029 under the assumed spread, wider than the 0.02 floor needed to tell a tie from a win. The selection slice was raised to 12,800 so the partition search sees as many labelled counterfactuals as the DAS selection step.

Network init seed 1 is also the init seed of cohort network 1; the test that used it only checked an intervention identity on the untrained network and read no accuracy.

Not generated or seen before the seal: cohort networks 1 to 11 after training, and data seeds 10,001 to 10,011, 20,001 to 20,011, 30,001 to 30,011, 40,001 to 40,011 and 50,001 to 50,011.
