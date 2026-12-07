"""Compare the clean rerun of the sealed extension against the first run, by the rules in PROTOCOL.md "Rerun tolerance".

Rules: per network every IIA within the stated tolerance and the same chosen rotation seed and partition; the mean
difference within the stated tolerance; the same decision; timings excluded. The rerun's own outputs also go through
the independent validator's internal checks. Does not import the runner or the library.

Usage: python3 validate/compare_rerun.py <first_run_dir> <rerun_dir> <rerun_receipt> <out_json>
"""
import gzip
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

PKG = v.PKG
IIA_FIELDS = ("das_test_iia", "partition_selection_iia", "partition_test_iia", "localist_algorithm1_test_iia", "brute_force_test_iia")
EXCLUDED = ["network-*.json seconds", "extension.json seconds_total", "extension.json per_network[*].seconds", "progress.jsonl t"]
COMMAND = ("cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
           "PYTHONPYCACHEPREFIX=./.rerun-nocache/pycache "
           "XDG_CACHE_HOME=./.rerun-nocache/xdg "
           "TORCH_HOME=./.rerun-nocache/torch "
           "python3 -m prt heavy -- python3 -B ./scripts/"
           "launch_extension.py results/rerun-extension rerun-extension.json.gz")


def tolerances(text):
    m = re.search(r"every IIA within (\d+(?:\.\d+)?) and the same chosen rotation seed and partition; "
                  r"the mean difference within (\d+(?:\.\d+)?); and the same decision", text)
    if not m:
        sys.exit("PROTOCOL.md rerun tolerance sentence not found")
    return float(m.group(1)), float(m.group(2))


def iia_values(rec):
    vals = {f: rec.get(f) for f in IIA_FIELDS}
    for r in rec.get("das_rotation_seeds", []):
        for f in ("selection_iia", "test_iia"):
            vals[f"das_rotation_seeds[{r['rotation_seed']}].{f}"] = r.get(f)
    return vals


def main(first_dir, rerun_dir, rerun_receipt, out):
    protocol = v.read_bytes("PROTOCOL.md").decode()
    iia_tol, mean_tol = tolerances(protocol)
    a, b = v.load_bundle(first_dir), v.load_bundle(rerun_dir)
    b["receipt"] = json.loads(gzip.decompress(v.read_bytes(rerun_receipt)))
    differences, compared, info = [], set(), {"max_abs_iia_difference": 0.0, "identical_bit_strings": {}, "max_abs_d_difference": 0.0}

    seeds_a, seeds_b = sorted(a["networks"]), sorted(b["networks"])
    if seeds_a != seeds_b:
        differences.append({"field": "network files", "first": seeds_a, "rerun": seeds_b})
    for name in seeds_a:
        if name not in b["networks"]:
            continue
        x, y = a["networks"][name], b["networks"][name]
        for field in ("included", "das_chosen_rotation_seed"):
            compared.add(f"network-*.json {field}")
            if x.get(field) != y.get(field):
                differences.append({"field": f"{name} {field}", "first": x.get(field), "rerun": y.get(field)})
        for field in ("partition_v1", "partition_v2"):
            compared.add(f"network-*.json {field} (as a set)")
            if set(x.get(field, [])) != set(y.get(field, [])):
                differences.append({"field": f"{name} {field}", "first": x.get(field), "rerun": y.get(field)})
        compared.add("network-*.json factual_test_accuracy")
        fa = abs(x["factual_test_accuracy"] - y["factual_test_accuracy"])
        if fa > iia_tol:
            differences.append({"field": f"{name} factual_test_accuracy", "first": x["factual_test_accuracy"], "rerun": y["factual_test_accuracy"]})
        xi, yi = iia_values(x), iia_values(y)
        for field in sorted(set(xi) | set(yi)):
            generic = re.sub(r"\[\d+\]", "[*]", field)
            compared.add(f"network-*.json {generic}")
            if xi.get(field) is None or yi.get(field) is None:
                differences.append({"field": f"{name} {field}", "first": xi.get(field), "rerun": yi.get(field)})
                continue
            gap = abs(xi[field] - yi[field])
            info["max_abs_iia_difference"] = max(info["max_abs_iia_difference"], gap)
            if gap > iia_tol:
                differences.append({"field": f"{name} {field}", "first": xi[field], "rerun": yi[field], "abs_difference": gap})
        info["max_abs_d_difference"] = max(info["max_abs_d_difference"], abs(x["difference"] - y["difference"]))
        info["identical_bit_strings"][name] = {f: x.get(f) == y.get(f) for f in v.BIT_FIELDS}

    xa, ya = a["extension"]["analysis"], b["extension"]["analysis"]
    compared.update(["extension.json analysis.mean_difference", "extension.json analysis.decision"])
    gap = abs(xa.get("mean_difference", 99) - ya.get("mean_difference", -99))
    info["mean_difference"] = {"first": xa.get("mean_difference"), "rerun": ya.get("mean_difference"), "abs_difference": gap}
    if gap > mean_tol:
        differences.append({"field": "analysis.mean_difference", "first": xa.get("mean_difference"), "rerun": ya.get("mean_difference")})
    if xa.get("decision") != ya.get("decision"):
        differences.append({"field": "analysis.decision", "first": xa.get("decision"), "rerun": ya.get("decision")})
    for key in ("one_sided_95_lower", "ci90", "sd_difference", "networks_with_positive_difference", "mean_das_test_iia",
                "mean_partition_test_iia", "mean_min_concentration", "spearman_concentration_vs_difference", "mechanism_check"):
        info[f"analysis.{key}"] = {"first": xa.get(key), "rerun": ya.get(key)}

    rerun_checks, recomputed = v.validate(b)
    failed = [c for c in rerun_checks if not c["ok"]]
    receipt = b["receipt"]
    record = {
        "label": "clean rerun",
        "environment": ("same locked environment, environment/.venv built from environment/uv.lock (sha256 "
                        f"{a['seal']['files'].get('environment/uv.lock', '')}); no new environment build; bytecode off "
                        "(PYTHONDONTWRITEBYTECODE=1, python3 -B, PYTHONPYCACHEPREFIX on an empty directory so no cached bytecode "
                        "was read); XDG_CACHE_HOME and TORCH_HOME on the same empty directory; credential-named variables "
                        "removed by scripts/launch_extension.py"),
        "commands": [COMMAND],
        "rerun_outputs": rerun_dir,
        "rerun_receipt": {"path": rerun_receipt, "returncode": receipt.get("returncode"), "timed_out": receipt.get("timed_out"),
                          "seconds": receipt.get("seconds"),
                          "input_sha256_equal_seal": all(receipt.get("input_sha256", {}).get(os.path.join(PKG, rel)) == a["seal"]["files"].get(rel)
                                                         for rel in v.RECEIPT_KEYS)},
        "compared": sorted(compared),
        "excluded_fields": EXCLUDED,
        "tolerances": {"every IIA, per network": iia_tol, "mean difference": mean_tol,
                       "chosen rotation seed, partition sets, inclusion, decision": "exact"},
        "matched": not differences and receipt.get("returncode") == 0,
        "differences": differences,
        "rerun_internal_validation": {"checks": len(rerun_checks), "failed": failed,
                                      "primary_endpoint": recomputed.get("primary_endpoint"), "decision": recomputed.get("decision")},
        "informational": info,
    }
    with open(os.path.join(PKG, out), "x") as f:
        f.write(json.dumps(record, indent=1) + "\n")
    print(json.dumps({k: record[k] for k in ("matched", "differences")} | {"max_abs_iia_difference": info["max_abs_iia_difference"],
                     "mean": info["mean_difference"], "rerun_checks_failed": len(failed)}, indent=1))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
