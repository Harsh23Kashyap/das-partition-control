# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop (arm64, Darwin 25.6.0).

## Tools

- Python 3.11.15 (Homebrew), uv 0.11.31.
- Locked with uv: torch 2.15.0, numpy 1.26.4, pytest 8.3.5 and their dependencies. environment/uv.lock resolves 36 packages across platforms (the Linux CUDA packages listed for torch are not installed on macOS).
- Not installed: pyvene, transformers, datasets. The experiment is reimplemented in src/das_eq.py.

## Install commands used

```
cd environment
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python 3.11
uv sync --python 3.11
```

Lock resolved in 0.48 s; sync took 2.0 s from the shared wheel cache.

## Lockfiles and pinned inputs

- environment/uv.lock sha256 3ad68efb57f9a715585c7c838097bf900742c643fc62ecb12b26df866a1d4390
- environment/pyproject.toml sha256 cc2deb6d9ec6fa2dbed46bd7792ca17229b0d920227c3122273a082519f9e48f
- No data is downloaded: every example is drawn from a seeded generator in src/das_eq.py.
- Reference code read but not installed: pyvene at commit 9e333904dcf9e597ca76170010d17f4d4580de8d (Apache-2.0).
- Paper: arXiv 2303.02536v4, PDF sha256 73eb70a24f0d67ed538152b42e6e77de5ecc14e0f537347c8ea35da945519f36.

## Preflight

- Smoke test at tiny sizes: the learned rotation stays orthogonal to 2.4e-7; 12,870 partitions and 514 window pairs enumerate; counterfactual labels are balanced (0.497 positive of 32,000) and the three intervention types split 10,830, 10,541 and 10,629.
- tests/test_das_eq.py: 11 passed in 19.1 s.
- Baseline at the notebook's scale on one network, through `prt heavy` with 4 threads while other jobs shared the machine: 79.4 s wall time in total; each DAS rotation took 13.8 to 21.1 s (1,280,000 examples, 10 epochs); the network trained in about 9 s.

## Extension cost (estimate, not measured)

9 networks at about 75 s each is about 11 minutes; with both replacement networks about 14 minutes. One run plus a clean rerun fits the 30-minute budget only if the machine is not more loaded than during the baseline.

## Disk

results/baseline holds 19 KB. No model or dataset files are stored.
