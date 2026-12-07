"""Sealed extension: DAS against the exhaustive 8 plus 8 neuron-partition control, one row per trained network.

Checks the protocol seal before starting and refuses to overwrite results/extension/.
Usage: python scripts/run_extension.py [out_dir]
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import torch

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", str(PKG.parents[1] / "toolkit")))
import das_eq as d  # noqa: E402
from prt import integrity  # noqa: E402

CONFIG = {
    "network_seeds": [1, 2, 3, 4, 5, 6, 7, 8, 9], "replacement_seeds": [10, 11], "layer": 1, "k": 8,
    "mlp": {"n": 1_048_576, "epochs": 3, "batch": 1024, "lr": 1e-3, "data_seed_base": 10_000},
    "das": {"n": 1_280_000, "epochs": 10, "batch": 6400, "lr": 1e-3, "data_seed_base": 20_000, "rotation_seeds": [0, 1, 2]},
    "selection_slice": {"n": 12_800, "seed_base": 30_000},
    "test_slice": {"n": 12_800, "seed_base": 40_000},
    "factual_test": {"n": 10_000, "seed_base": 50_000},
    "inclusion_factual_accuracy": 0.99,
    "min_included": 9,
    "success_margin": 0.02, "equivalence_margin": 0.02, "mechanism_concentration_max": 0.90,
    "discordant_floor": 50,
    "threads": 4,
}
# One-sided 95% t quantiles by degrees of freedom; the same values bound a two-sided 90% interval.
T_95_ONE_SIDED = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833}


def refuse_unless_sealed(pkg):
    if not (pkg / "results" / "freeze.json").exists():
        sys.exit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(str(pkg))
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))


def bits(t):
    return "".join("1" if v else "0" for v in t.tolist())


def mcnemar_exact(n10, n01):
    n = n10 + n01
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(n10, n01) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def spearman(a, b):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for pos, i in enumerate(order):
            r[i] = float(pos)
        return r
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


def run_network(s, c, log):
    k, layer = c["k"], c["layer"]
    t0 = time.time()
    m = c["mlp"]
    model = d.train_mlp(s, m["n"], m["epochs"], m["batch"], m["lr"], m["data_seed_base"] + s)
    fx, fy = d.factual(c["factual_test"]["n"], c["factual_test"]["seed_base"] + s)
    row = {"network_seed": s, "factual_test_accuracy": d.accuracy(model, fx, fy)}
    row["included"] = row["factual_test_accuracy"] >= c["inclusion_factual_accuracy"]
    log({"network_seed": s, "step": "mlp", **row})
    if not row["included"]:
        row["seconds"] = round(time.time() - t0, 2)
        return row

    das_cfg = c["das"]
    train = d.counterfactual(das_cfg["n"], das_cfg["data_seed_base"] + s)
    sel = d.counterfactual(c["selection_slice"]["n"], c["selection_slice"]["seed_base"] + s)
    test = d.counterfactual(c["test_slice"]["n"], c["test_slice"]["seed_base"] + s)
    rots = []
    for r in das_cfg["rotation_seeds"]:
        w = d.train_das(model, train, k, r, das_cfg["epochs"], das_cfg["batch"], das_cfg["lr"], layer,
                        log=lambda rec, r=r: log({"network_seed": s, "step": "das", "rotation_seed": r, **rec}))
        rots.append({"rotation_seed": r, "w": w,
                     "selection_iia": d.correct_rotated(model, sel, w, k, layer).float().mean().item(),
                     "test_iia": d.correct_rotated(model, test, w, k, layer).float().mean().item()})
    chosen = max(rots, key=lambda x: x["selection_iia"])
    w = chosen["w"]
    das_test = d.correct_rotated(model, test, w, k, layer)

    s1, s2 = d.partition_alignments(k)
    m1, m2 = d.masks_from_sets(s1, s2)
    sel_iia = d.correct_neurons(model, sel, m1, m2, layer).float().mean(1)
    pick = int(sel_iia.argmax())
    part_test = d.correct_neurons(model, test, m1[pick:pick + 1], m2[pick:pick + 1], layer)[0]

    loc = d.localist_from_rotation(w)
    bs1, bs2 = d.window_alignments()
    bm1, bm2 = d.masks_from_sets(bs1, bs2)
    b_pick = int(d.correct_neurons(model, sel, bm1, bm2, layer).float().mean(1).argmax())
    brute_test = d.correct_neurons(model, test, bm1[b_pick:b_pick + 1], bm2[b_pick:b_pick + 1], layer)[0]

    n10 = int((das_test & ~part_test).sum())
    n01 = int((~das_test & part_test).sum())
    top1 = set((w[:, :k] ** 2).sum(1).topk(k).indices.tolist())
    row.update({
        "das_rotation_seeds": [{key: x[key] for key in ("rotation_seed", "selection_iia", "test_iia")} for x in rots],
        "das_chosen_rotation_seed": chosen["rotation_seed"],
        "das_test_iia": das_test.float().mean().item(),
        "partition_v1": list(s1[pick]), "partition_v2": list(s2[pick]),
        "partition_selection_iia": sel_iia[pick].item(),
        "partition_test_iia": part_test.float().mean().item(),
        "difference": das_test.float().mean().item() - part_test.float().mean().item(),
        "das_only_correct": n10, "partition_only_correct": n01, "mcnemar_p": mcnemar_exact(n10, n01),
        "concentration_v1": d.concentration(w, k, 0), "concentration_v2": d.concentration(w, k, 1),
        "das_top_v1_overlap_with_partition_v1": len(top1 & set(s1[pick])) / k,
        "localist_algorithm1_test_iia": d.correct_rotated(model, test, loc, k, layer).float().mean().item(),
        "brute_force_test_iia": brute_test.float().mean().item(),
        "test_labels": bits(test["label"].bool()), "das_correct": bits(das_test), "partition_correct": bits(part_test),
        "seconds": round(time.time() - t0, 2),
    })
    return row


def analyse(rows, c):
    inc = [r for r in rows if r["included"]]
    out = {"included": len(inc), "excluded_seeds": [r["network_seed"] for r in rows if not r["included"]]}
    if len(inc) < c["min_included"]:
        out["decision"] = "inconclusive: too few included networks"
        return out
    diffs = [r["difference"] for r in inc]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1))
    se = sd / math.sqrt(n)
    t = T_95_ONE_SIDED[n - 1]
    lower, upper = mean - t * se, mean + t * se
    conc = [min(r["concentration_v1"], r["concentration_v2"]) for r in inc]
    out.update({
        "mean_difference": mean, "sd_difference": sd, "se_difference": se,
        "one_sided_95_lower": lower, "ci90": [lower, upper], "networks_with_positive_difference": sum(x > 0 for x in diffs),
        "mean_das_test_iia": sum(r["das_test_iia"] for r in inc) / n,
        "mean_partition_test_iia": sum(r["partition_test_iia"] for r in inc) / n,
        "mean_min_concentration": sum(conc) / n,
        "networks_below_discordant_floor": sum((r["das_only_correct"] + r["partition_only_correct"]) < c["discordant_floor"] for r in inc),
    })
    eq = c["equivalence_margin"]
    if lower > c["success_margin"]:
        out["decision"] = "supported: DAS exceeds the exhaustive partition control by more than the success margin"
    elif -eq < lower and upper < eq:
        out["decision"] = "tie: the 90% interval lies inside the equivalence margin"
    elif upper < 0:
        out["decision"] = "contradicted: the partition control beats DAS"
    else:
        out["decision"] = "inconclusive"
    out["spearman_concentration_vs_difference"] = spearman(conc, diffs)
    out["mechanism_check"] = ("consistent" if out["mean_min_concentration"] < c["mechanism_concentration_max"]
                              else "not consistent: DAS subspaces are close to neuron-aligned")
    return out


def main(out_dir="results/extension"):
    refuse_unless_sealed(PKG)
    out = PKG / out_dir
    if out.exists() and any(out.iterdir()):
        sys.exit(f"refusing to overwrite {out}")
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(CONFIG["threads"])
    t0 = time.time()
    progress = out / "progress.jsonl"
    log = lambda rec: integrity.append_progress(progress, {"t": round(time.time() - t0, 2), **rec})
    rows = []
    for s in CONFIG["network_seeds"] + CONFIG["replacement_seeds"]:
        if s in CONFIG["replacement_seeds"] and sum(r["included"] for r in rows) >= CONFIG["min_included"]:
            break
        row = run_network(s, CONFIG, log)
        rows.append(row)
        with integrity.open_new(out / f"network-{s}.json") as f:
            json.dump(row, f, indent=1)
        log({"network_seed": s, "step": "network_done", "seconds": row["seconds"]})
    summary = {"label": "actual local execution", "config": CONFIG, "torch": torch.__version__,
               "seconds_total": round(time.time() - t0, 2),
               "per_network": [{key: v for key, v in r.items() if key not in ("test_labels", "das_correct", "partition_correct")} for r in rows],
               "analysis": analyse(rows, CONFIG)}
    with integrity.open_new(out / "extension.json") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["analysis"], indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:2])
