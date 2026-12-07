"""Check a network-comparison export from the bench against the bundled data.json. Usage: python3 website/tools/check_export.py <file>"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
NETWORK_FIELDS = (
    "network_seed", "factual_test_accuracy", "das_chosen_rotation_seed", "das_test_iia", "partition_v1", "partition_v2",
    "partition_test_iia", "difference", "das_only_correct", "partition_only_correct", "mcnemar_p", "concentration_v1",
    "das_top_v1_overlap_with_partition_v1", "localist_algorithm1_test_iia", "brute_force_test_iia", "evidence",
)


def recount(row):
    a, b = row["das_correct"], row["partition_correct"]
    return {
        "network_seed": row["network_seed"],
        "examples": len(a),
        "das_correct_total": a.count("1"),
        "partition_correct_total": b.count("1"),
        "das_only_correct": sum(1 for x, y in zip(a, b) if x == "1" and y == "0"),
        "partition_only_correct": sum(1 for x, y in zip(a, b) if x == "0" and y == "1"),
    }


def check(exp, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} differs from the bundled data.json")
    claim_ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not all in data.json")
    if exp.get("kind") != "network comparison":
        problems.append("kind is not 'network comparison'")
    rows = {r["network_seed"]: r for r in data["networks"]}
    nets = exp.get("networks", [])
    if len(nets) != 2 or len(exp.get("recount", [])) != 2:
        problems.append("export must hold two networks and two recounts")
        return problems
    for net, sent in zip(nets, exp["recount"]):
        row = rows.get(net.get("network_seed"))
        if row is None:
            problems.append(f"network {net.get('network_seed')} is not in data.json")
            continue
        for k in NETWORK_FIELDS:
            if net.get(k) != row[k]:
                problems.append(f"network {row['network_seed']}: {k} differs from data.json")
        mine = recount(row)
        if sent != mine:
            problems.append(f"network {row['network_seed']}: browser recount differs from the recount of the stored strings")
        if mine["das_only_correct"] != row["das_only_correct"] or mine["partition_only_correct"] != row["partition_only_correct"]:
            problems.append(f"network {row['network_seed']}: stored disagreement counts differ from the 0/1 strings")
        n = mine["examples"]
        if abs(mine["das_correct_total"] / n - row["das_test_iia"]) > 1e-6 or abs(mine["partition_correct_total"] / n - row["partition_test_iia"]) > 1e-6:
            problems.append(f"network {row['network_seed']}: test IIA differs from the 0/1 strings")
        if abs(row["das_test_iia"] - row["partition_test_iia"] - row["difference"]) > 1e-6:
            problems.append(f"network {row['network_seed']}: d is not DAS minus partition")
    return problems


def main():
    exp = json.load(open(sys.argv[1]))
    path = next((p for p in CANDIDATES if os.path.exists(p)), None)
    if path is None:
        print("export check FAIL: no data.json next to the site")
        sys.exit(1)
    problems = check(exp, json.load(open(path)))
    for p in problems:
        print("FAIL", p)
    nets = ", ".join(str(n.get("network_seed")) for n in exp.get("networks", []))
    print(f"export check {'FAIL' if problems else 'PASS'}: networks {nets}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
