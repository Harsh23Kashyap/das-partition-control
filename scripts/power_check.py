"""Discriminating-power check on the development slice: one calculation from results/baseline/baseline.json."""
import json
import math
import os
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", str(PKG.parents[1] / "toolkit")))
from prt import integrity  # noqa: E402

T_95_ONE_SIDED = {4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812, 11: 1.796}
ASSUMED_SD_BETWEEN_NETWORKS = 0.03
PRECISION_FLOOR = 0.02


def main():
    b = json.loads((PKG / "results/baseline/baseline.json").read_text())
    p = b["pilot_paired"]
    n, n10, n01 = p["n"], p["das_only_correct"], p["partition_only_correct"]
    d = (n10 - n01) / n
    se_within = math.sqrt((n10 + n01) / n - d ** 2) / math.sqrt(n)
    sd = math.sqrt(ASSUMED_SD_BETWEEN_NETWORKS ** 2 + se_within ** 2)
    rows = []
    for size in range(5, 13):
        half = T_95_ONE_SIDED[size - 1] * sd / math.sqrt(size)
        rows.append({"networks": size, "half_width_90": round(half, 4), "expected_lower_at_pilot": round(d - half, 4),
                     "clears_floor": half <= PRECISION_FLOOR})
    smallest = next(r["networks"] for r in rows if r["clears_floor"])
    record = {
        "label": "authored diagnostic", "inputs": {"results/baseline/baseline.json": integrity.sha256_file(str(PKG / "results/baseline/baseline.json"))},
        "ordering_on_dev": {"das": b["das_dev_iia_best"], "localist_algorithm1": b["localist_algorithm1"]["dev_iia"],
                            "brute_force": b["brute_force_windows"]["best_on_dev"]["dev_iia"]},
        "pilot_difference": d, "se_within_network": se_within,
        "assumed_sd_between_networks": ASSUMED_SD_BETWEEN_NETWORKS, "precision_floor_half_width": PRECISION_FLOOR,
        "by_cohort_size": rows, "smallest_cohort_clearing_floor": smallest,
    }
    with integrity.open_new(PKG / "results/power-check.json") as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
