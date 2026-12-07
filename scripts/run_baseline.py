"""Development-slice baseline: DAS against the paper's brute-force and localist baselines, plus the pilot
of the exhaustive neuron-partition control used for the discriminating-power check.

Network seed 0 only. Writes results/baseline/ and refuses to overwrite anything there.
"""
import json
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
    "network_seed": 0, "layer": 1, "k": 8,
    "mlp": {"n": 1_048_576, "epochs": 3, "batch": 1024, "lr": 1e-3, "data_seed": 10_000},
    "das": {"n": 1_280_000, "epochs": 10, "batch": 6400, "lr": 1e-3, "data_seed": 20_000, "rotation_seeds": [0, 1, 2]},
    "selection_slice": {"n": 2000, "seed": 30_000},
    "dev_slice": {"n": 12_800, "seed": 40_000},
    "factual_test": {"n": 10_000, "seed": 50_000},
    "train_iia_examples": 12_800,
    "threads": 4,
}


def main(out_dir):
    out = PKG / out_dir
    if out.exists() and any(out.iterdir()):
        sys.exit(f"refusing to overwrite {out}")
    torch.set_num_threads(CONFIG["threads"])
    progress = out / "progress.jsonl"
    log = lambda rec: integrity.append_progress(progress, {"t": round(time.time() - t0, 2), **rec})
    t0 = time.time()
    out.mkdir(parents=True, exist_ok=True)
    k, layer, c = CONFIG["k"], CONFIG["layer"], CONFIG

    m = c["mlp"]
    model = d.train_mlp(c["network_seed"], m["n"], m["epochs"], m["batch"], m["lr"], m["data_seed"])
    fx, fy = d.factual(c["factual_test"]["n"], c["factual_test"]["seed"])
    factual_acc = d.accuracy(model, fx, fy)
    log({"step": "mlp", "factual_test_accuracy": factual_acc})

    das_cfg = c["das"]
    train = d.counterfactual(das_cfg["n"], das_cfg["data_seed"])
    train_head = {key: v[:c["train_iia_examples"]] for key, v in train.items()}
    dev = d.counterfactual(c["dev_slice"]["n"], c["dev_slice"]["seed"])
    sel = d.counterfactual(c["selection_slice"]["n"], c["selection_slice"]["seed"])

    rotations, das_rows = {}, []
    for seed in das_cfg["rotation_seeds"]:
        ts = time.time()
        w = d.train_das(model, train, k, seed, das_cfg["epochs"], das_cfg["batch"], das_cfg["lr"], layer,
                        log=lambda rec, s=seed: log({"step": "das", "rotation_seed": s, **rec}))
        rotations[seed] = w
        das_rows.append({
            "rotation_seed": seed, "seconds": round(time.time() - ts, 2),
            "train_iia": d.correct_rotated(model, train_head, w, k, layer).float().mean().item(),
            "selection_iia": d.correct_rotated(model, sel, w, k, layer).float().mean().item(),
            "dev_iia": d.correct_rotated(model, dev, w, k, layer).float().mean().item(),
            "concentration_v1": d.concentration(w, k, 0), "concentration_v2": d.concentration(w, k, 1),
        })
        log({"step": "das_done", **das_rows[-1]})
    best = max(das_rows, key=lambda r: r["dev_iia"])
    best_w = rotations[best["rotation_seed"]]
    das_dev_correct = d.correct_rotated(model, dev, best_w, k, layer)

    loc = d.localist_from_rotation(best_w)
    loc_dev = d.correct_rotated(model, dev, loc, k, layer).float().mean().item()
    loc_sets = [sorted(int(r) for r in (loc[:, b * k:(b + 1) * k] != 0).any(1).nonzero().flatten()) for b in (0, 1)]

    def search(sets1, sets2, name):
        m1, m2 = d.masks_from_sets(sets1, sets2)
        sel_iia = d.correct_neurons(model, sel, m1, m2, layer).float().mean(1)
        dev_all = d.correct_neurons(model, dev, m1, m2, layer)
        dev_iia = dev_all.float().mean(1)
        pick = int(sel_iia.argmax())
        row = {
            "alignments": len(sets1),
            "chosen_on_selection": {"v1": list(sets1[pick]), "v2": list(sets2[pick]),
                                    "selection_iia": sel_iia[pick].item(), "dev_iia": dev_iia[pick].item()},
            "best_on_dev": {"v1": list(sets1[int(dev_iia.argmax())]), "v2": list(sets2[int(dev_iia.argmax())]),
                            "dev_iia": dev_iia.max().item()},
        }
        log({"step": name, **row})
        return row, dev_all[pick]

    brute, _ = search(*d.window_alignments(), "brute_force")
    partition, part_dev_correct = search(*d.partition_alignments(k), "exhaustive_partition_pilot")

    n10 = int((das_dev_correct & ~part_dev_correct).sum())
    n01 = int((~das_dev_correct & part_dev_correct).sum())
    record = {
        "label": "actual local execution", "slice": "development (network seed 0)", "config": CONFIG,
        "torch": torch.__version__, "seconds_total": round(time.time() - t0, 2),
        "factual_test_accuracy": factual_acc,
        "das": das_rows, "das_best_rotation_seed": best["rotation_seed"],
        "das_dev_iia_best": best["dev_iia"],
        "das_dev_iia_mean": sum(r["dev_iia"] for r in das_rows) / len(das_rows),
        "localist_algorithm1": {"dev_iia": loc_dev, "v1": loc_sets[0], "v2": loc_sets[1]},
        "brute_force_windows": brute,
        "exhaustive_partition_pilot": partition,
        "pilot_paired": {"n": len(dev["label"]), "das_only_correct": n10, "partition_only_correct": n01,
                         "difference": (n10 - n01) / len(dev["label"])},
    }
    with integrity.open_new(out / "baseline.json") as f:
        json.dump(record, f, indent=1)
    with integrity.open_new(out / "weights.pt", "xb") as f:
        torch.save({"mlp": model.state_dict(), "rotations": rotations, "localist": loc}, f)
    print(json.dumps({key: record[key] for key in ("seconds_total", "factual_test_accuracy", "das_dev_iia_best",
                                                   "das_dev_iia_mean", "localist_algorithm1", "pilot_paired")}))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline")
