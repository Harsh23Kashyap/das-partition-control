# Paper selection: Christopher Potts, Stanford

Checked 2026-12-02. Selection is speed first: at most 2 candidates, and the first one that passes the feasibility gate is chosen. No paper was named or offered by the professor.

Feasibility gate: CPU-only Apple laptop, free tools, pip or npm code, public data, a primary experiment that fits in 30 minutes of CPU time including its clean rerun (about 15 minutes per run, estimated conservatively), and a scale at which the effect still shows.

## Candidate 1: Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations

- Venue and year: CLeaR 2024 (the arXiv LaTeX source uses the clear2024 class); arXiv 2303.02536, v1 posted 2023-03-05, v4 posted 2024-02-21.
- Authors: Atticus Geiger, Zhengxuan Wu, Christopher Potts, Thomas Icard, Noah D. Goodman. Potts is author 3 of 5. Geiger and Wu are marked as equal contribution.
- Affiliation: the author block reads "Pr(Ai)2R Group, Stanford University" with stanford.edu addresses for all five authors, including cgpotts. Potts's group page lists Geiger (PhD 2023) and Wu (PhD 2026) among the PhD students for whom he was primary advisor.
- Open access: https://arxiv.org/abs/2303.02536v4 (PDF and LaTeX source), license CC BY 4.0.
- Code: pyvene, https://github.com/stanfordnlp/pyvene at commit 9e333904dcf9e597ca76170010d17f4d4580de8d. The LICENSE file is the Apache License, Version 2.0. PyPI release 0.1.8 gives "Apache License 2.0" and Python 3.9 or newer. Section 3.7 of the paper states that the hierarchical equality experiment was replicated with pyvene in tutorials/advanced_tutorials/DAS_Main_Introduction.ipynb. The paper also links its original codebase, https://github.com/atticusg/InterchangeInterventions/tree/zen ; it is not used here and its license was not checked.
- Data: nothing to download. The notebook's sampler draws fresh random 4-dimensional vectors (entries in [-1, 1], rounded to 2 decimals) for every example, so no data license applies.
- Gate:
  - Authorship: pass (arXiv API author list and the paper's author block).
  - Access: pass (arXiv, CC BY 4.0).
  - Artifact: pass (pip package under Apache-2.0 and a released notebook for this exact experiment).
  - Data: pass (synthetic, generated locally).
  - Compute fit: pass on an estimate; not measured. The network is a 3-layer MLP with 16 units per layer, and the learned rotation has 256 parameters. The released notebook trains the MLP on 1,048,576 examples for 3 epochs (257.7 s reported in its saved output) and the rotation on 1,280,000 counterfactual examples for 10 epochs (9 min 59 s reported, on a CUDA device). At that scale one CPU run may pass the 15-minute budget, so the plan is to cut the example counts.
  - Scale: expected to hold at reduced data, not yet measured. Figure 6a shows test interchange intervention accuracy (IIA) near 0.9 by epoch 4 at layer 1 with 8 dimensions per variable.
  - Result: pass. Compute time and the reduced scale are estimates to be measured in the baseline stage.
- Substance scores (my judgment):
  - Scientific value 24/30: a gradient-based alignment search that the paper reports at 1.00 IIA where the best localist alignment reaches 0.73 and brute-force search 0.60.
  - Centrality 20/25: Potts is a co-author and was primary PhD advisor to both lead authors; causal abstraction is a main line of his group's interpretability work.
  - Headroom 14/20: Table 1 reports the best of 3 rotation seeds on training data while Figure 6 plots means near 0.95 on test data; the brute-force and localist baselines are not in the released notebook; each setting uses one frozen network.
  - Scale invariance 13/15: the claim is about a 16-unit network on synthetic data, so the paper's own scale runs here.
  - Application and fit 9/10: interpretability of a trained network with released code, which matches an NLP, interpretability and linguistics focus.
  - Total: 80/100.

## Candidate 2: pyvene: A Library for Understanding and Improving PyTorch Models via Interventions

- arXiv 2403.07809v1 (2024). Authors: Zhengxuan Wu, Atticus Geiger, Aryaman Arora, Jing Huang, Zheng Wang, Noah D. Goodman, Christopher D. Manning, Christopher Potts. Potts is author 8 of 8.
- Code: the same repository and Apache-2.0 license as candidate 1.
- Not gated and not scored: candidate 1 passed first. Venue, data and compute were not checked.

## Chosen paper

Chosen paper: Finding Alignments Between Interpretable Causal Variables and Distributed Neural Representations (Geiger, Wu, Potts, Icard, Goodman; arXiv 2303.02536v4).

Why it won: it passed the gate first, the network is small enough to train on this CPU, the code for this exact experiment is a pip package under Apache-2.0, the data is synthetic, and the topic is interpretability.

Result to reproduce: hierarchical equality task, 16 hidden units, layer 1, 8 dimensions per intermediate variable. The paper reports IIA 1.00 for distributed alignment search against 0.60 for brute-force search and 0.73 for the closest localist alignment (Table 1).
