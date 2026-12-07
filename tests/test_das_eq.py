import json
import subprocess
import sys
from pathlib import Path

import pytest
import torch

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import das_eq as d  # noqa: E402


def test_factual_labels_follow_the_task():
    x, y = d.factual(4000, 1)
    expected = (x[:, 0:4] == x[:, 4:8]).all(1) == (x[:, 8:12] == x[:, 12:16]).all(1)
    assert torch.equal(y.bool(), expected)
    assert 0.4 < y.float().mean().item() < 0.6


def test_sources_fix_their_variable():
    data = d.counterfactual(3000, 2)
    both = data["itype"] == 2
    v1, v2 = d.eq_wx(data["src_wx"]), d.eq_yz(data["src_yz"])
    assert torch.equal(data["label"][both].bool(), (v1 == v2)[both])
    only_v1 = data["itype"] == 0
    assert torch.equal(data["label"][only_v1].bool(), (v1 == d.eq_yz(data["base"]))[only_v1])
    assert sorted(torch.bincount(data["itype"]).tolist())[0] > 900


def test_data_is_deterministic_per_seed():
    a, b = d.counterfactual(500, 7), d.counterfactual(500, 7)
    assert all(torch.equal(a[k], b[k]) for k in a)
    assert not torch.equal(a["base"], d.counterfactual(500, 8)["base"])


def test_identity_rotation_equals_neuron_swap():
    torch.manual_seed(0)
    model = d.MLP()
    data = d.counterfactual(256, 3)
    hb, h1, h2 = d.hidden_triplet(model, data)
    rot = d.rotated_logits(model, hb, h1, h2, data["itype"], torch.eye(16), 8)
    m1, m2 = d.masks_from_sets([range(0, 8)], [range(8, 16)])
    neu = d.neuron_logits(model, hb, h1, h2, data["itype"], m1, m2)[0]
    assert torch.allclose(rot, neu, atol=1e-6)


def test_signed_permutation_rotation_equals_its_neuron_sets():
    torch.manual_seed(1)
    model = d.MLP()
    data = d.counterfactual(256, 4)
    w = torch.linalg.qr(torch.randn(16, 16))[0]
    loc = d.localist_from_rotation(w)
    assert torch.equal(loc.abs().sum(0), torch.ones(16)) and torch.equal(loc.abs().sum(1), torch.ones(16))
    s1 = (loc[:, :8] != 0).any(1).nonzero().flatten().tolist()
    s2 = (loc[:, 8:] != 0).any(1).nonzero().flatten().tolist()
    m1, m2 = d.masks_from_sets([s1], [s2])
    assert torch.equal(d.correct_rotated(model, data, loc, 8), d.correct_neurons(model, data, m1, m2)[0])


def test_alignment_counts():
    assert len(d.partition_alignments(8)[0]) == 12870
    s1, s2 = d.window_alignments((8,))
    assert len(s1) == 2 and all(not set(a) & set(b) for a, b in zip(s1, s2))


def test_concentration_bounds():
    assert d.concentration(torch.eye(16), 8, 0) == pytest.approx(1.0)
    w = torch.linalg.qr(torch.randn(16, 16, generator=torch.Generator().manual_seed(0)))[0]
    assert 0.5 <= d.concentration(w, 8, 0) <= 1.0


def _run_extension(pkg_copy):
    script = pkg_copy / "scripts" / "run_extension.py"
    return subprocess.run([sys.executable, str(script), "results/extension"], cwd=pkg_copy,
                          capture_output=True, text=True, timeout=120)


@pytest.fixture
def pkg_copy(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "scripts" / "run_extension.py").write_text((PKG / "scripts" / "run_extension.py").read_text())
    (tmp_path / "src" / "das_eq.py").write_text((PKG / "src" / "das_eq.py").read_text())
    (tmp_path / "results").mkdir()
    return tmp_path


def _env_toolkit():
    return str(PKG.parents[1] / "toolkit")


def test_runner_refuses_without_seal(pkg_copy, monkeypatch):
    monkeypatch.setenv("PRT_TOOLKIT", _env_toolkit())
    r = _run_extension(pkg_copy)
    assert r.returncode != 0 and "no seal" in r.stderr


def test_runner_refuses_on_changed_seal(pkg_copy, monkeypatch):
    monkeypatch.setenv("PRT_TOOLKIT", _env_toolkit())
    (pkg_copy / "results" / "freeze.json").write_text(json.dumps({"files": {"src/das_eq.py": "0" * 64}}))
    r = _run_extension(pkg_copy)
    assert r.returncode != 0 and "changed: src/das_eq.py" in r.stderr


def test_runner_refuses_to_overwrite(pkg_copy, monkeypatch):
    monkeypatch.setenv("PRT_TOOLKIT", _env_toolkit())
    sys.path.insert(0, _env_toolkit())
    from prt import integrity
    integrity.seal(str(pkg_copy), ["src/das_eq.py"])
    (pkg_copy / "results" / "extension").mkdir()
    (pkg_copy / "results" / "extension" / "extension.json").write_text("{}")
    r = _run_extension(pkg_copy)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr
    assert (pkg_copy / "results" / "extension" / "extension.json").read_text() == "{}"


def test_analysis_decisions():
    sys.path.insert(0, str(PKG / "scripts"))
    sys.path.insert(0, _env_toolkit())
    import run_extension as ext
    base = {"included": True, "concentration_v1": 0.7, "concentration_v2": 0.7, "das_test_iia": 0.95,
            "partition_test_iia": 0.7, "das_only_correct": 100, "partition_only_correct": 10}
    rows = [{**base, "network_seed": i, "difference": 0.25 + 0.01 * i} for i in range(10)]
    assert ext.analyse(rows, ext.CONFIG)["decision"].startswith("supported")
    ties = [{**base, "network_seed": i, "difference": 0.001 * (i - 4.5)} for i in range(10)]
    assert ext.analyse(ties, ext.CONFIG)["decision"].startswith("tie")
    few = [{**base, "network_seed": i, "included": i < 7, "difference": 0.3} for i in range(10)]
    assert ext.analyse(few, ext.CONFIG)["decision"].startswith("inconclusive")
    assert ext.mcnemar_exact(10, 10) == pytest.approx(1.0)
