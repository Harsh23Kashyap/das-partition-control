"""Independent validator for the sealed extension run.

Recomputes every per-network count, test IIA, paired difference, McNemar p-value, the t interval and
the decision from the 0/1 strings in the network files, using PROTOCOL.md and the IIA definition of
arXiv 2303.02536v4 Section 3.6 (share of examples where the intervened network's output equals the
high-level model's counterfactual output). It does not import the runner or the library.

Usage: python3 validate/validate_extension.py [run_dir] [out_json | --dry-run]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLOAT_TOL = 1e-6  # stored IIAs are float32 means; one example moves an IIA by 1/12,800 = 7.8e-5
BIT_FIELDS = ("test_labels", "das_correct", "partition_correct")
RECEIPT_KEYS = ("scripts/run_extension.py", "src/das_eq.py", "environment/uv.lock", "PROTOCOL.md")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def protocol_constants(text):
    """Every constant the checks use, parsed from the sealed protocol text; a missing phrase is a failure."""
    pat = {
        "cohort": r"Network seeds (\d+) to (\d+), run in order",
        "replacements": r"replacement seeds (\d+) and then (\d+)",
        "inclusion": r"factual test accuracy is at least (\d+(?:\.\d+)?)",
        "test_n": r"same ([\d,]+) test examples",
        "t": r"t = (\d+(?:\.\d+)?), (\d+) degrees of freedom",
        "success": r"supported if L > (\d+(?:\.\d+)?)",
        "tie": r"tie if -(\d+(?:\.\d+)?) < L and U < (\d+(?:\.\d+)?)",
        "contradicted": r"contradicted if U < (\d+(?:\.\d+)?)",
        "discordant": r"at least (\d+) test examples where exactly one method is right",
        "concentration": r"averages below (\d+(?:\.\d+)?) across networks",
        "partitions": r"score all ([\d,]+) partitions",
        "rotation_seeds": r"rotation seeds (\d+), (\d+) and (\d+)",
        "units_k": r"\((\d+) units, layer (\d+), (\d+) dimensions per variable",
        "seeds": r"network training data seed ([\d,]+) \+ s.*?DAS training data seed ([\d,]+) \+ s.*?"
                 r"selection slice seed ([\d,]+) \+ s \(([\d,]+)\), test slice seed ([\d,]+) \+ s \(([\d,]+)\), "
                 r"factual test seed ([\d,]+) \+ s \(([\d,]+)\)",
    }
    found, missing = {}, []
    for key, p in pat.items():
        m = re.search(p, text, re.S)
        if not m:
            missing.append(key)
            continue
        vals = [float(g.replace(",", "")) for g in m.groups()]
        found[key] = vals
    return found, missing


def mcnemar_exact(n10, n01):
    n = n10 + n01
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(n10, n01) + 1))
    return min(1.0, 2 * tail / (1 << n))


def average_ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    ranks = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for p in range(i, j + 1):
            ranks[order[p]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def load_bundle(run_dir):
    names = sorted(os.listdir(os.path.join(PKG, run_dir)))
    seal = json.loads(read_bytes("results/freeze.json"))
    return {
        "run_dir": run_dir,
        "networks": {n: json.loads(read_bytes(f"{run_dir}/{n}")) for n in names if re.fullmatch(r"network-\d+\.json", n)},
        "extension": json.loads(read_bytes(f"{run_dir}/extension.json")),
        "progress": [json.loads(line) for line in read_bytes(f"{run_dir}/progress.jsonl").decode().splitlines() if line.strip()],
        "receipt": json.loads(gzip.decompress(read_bytes("results/receipts/extension.json.gz"))),
        "seal": seal,
        "sealed_bytes": {rel: read_bytes(rel) for rel in seal["files"]},
        "protocol_text": read_bytes("PROTOCOL.md").decode(),
    }


def validate(b):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    const, missing = protocol_constants(b["protocol_text"])
    if not check("protocol constants parsed from PROTOCOL.md", not missing, f"missing: {missing}" if missing else f"{len(const)} phrases"):
        return checks, {}
    first, last = map(int, const["cohort"])
    cohort = list(range(first, last + 1))
    replacements = [int(x) for x in const["replacements"]]
    floor, n_test = const["inclusion"][0], int(const["test_n"][0])
    t_value, df = const["t"][0], int(const["t"][1])
    units, layer, k = map(int, const["units_k"])

    # Hashes: the protocol text in hand, the seal and the run receipt name the same bytes.
    changed = [rel for rel, digest in b["seal"]["files"].items() if sha(b["sealed_bytes"].get(rel, b"")) != digest]
    check("every sealed file still matches results/freeze.json", not changed, f"changed: {changed}" if changed else f"{len(b['seal']['files'])} files")
    check("PROTOCOL.md read for constants is the sealed PROTOCOL.md", sha(b["protocol_text"].encode()) == b["seal"]["files"].get("PROTOCOL.md"))
    # The receipt holds absolute paths from the machine that ran it; match on the package-relative tail so a moved copy checks the same files.
    rec_hashes = {next((rel for rel in RECEIPT_KEYS if p.replace(os.sep, "/").endswith("/" + rel)), os.path.relpath(p, PKG)): h
                  for p, h in b["receipt"].get("input_sha256", {}).items()}
    check("receipt input hashes equal the seal for runner, library, lockfile and protocol",
          all(rec_hashes.get(rel) == b["seal"]["files"].get(rel) for rel in RECEIPT_KEYS),
          json.dumps({rel: (rec_hashes.get(rel) or "")[:12] for rel in RECEIPT_KEYS}))
    check("receipt: exit 0, not timed out, runner wrote to this run directory",
          b["receipt"].get("returncode") == 0 and b["receipt"].get("timed_out") is False and b["receipt"]["cmd"][-1] == b["run_dir"],
          f"cmd tail {b['receipt']['cmd'][-1]}")
    check("12,870 partitions in the protocol equals C(16, 8)", int(const["partitions"][0]) == math.comb(units, k) and units == 2 * k)

    cfg = b["extension"].get("config", {})
    seeds = [int(x) for x in const["seeds"]]
    check("run config matches the protocol (cohort, replacements, layer, k, rotation seeds, slice seeds and sizes, margins)",
          cfg.get("network_seeds") == cohort and cfg.get("replacement_seeds") == replacements and cfg.get("layer") == layer
          and cfg.get("k") == k and cfg.get("das", {}).get("rotation_seeds") == [int(x) for x in const["rotation_seeds"]]
          and cfg.get("mlp", {}).get("data_seed_base") == seeds[0] and cfg.get("das", {}).get("data_seed_base") == seeds[1]
          and cfg.get("selection_slice") == {"n": seeds[3], "seed_base": seeds[2]}
          and cfg.get("test_slice") == {"n": seeds[5], "seed_base": seeds[4]} and seeds[5] == n_test
          and cfg.get("factual_test") == {"n": seeds[7], "seed_base": seeds[6]}
          and cfg.get("inclusion_factual_accuracy") == floor and cfg.get("success_margin") == const["success"][0]
          and cfg.get("equivalence_margin") == const["tie"][0] and cfg.get("discordant_floor") == int(const["discordant"][0])
          and cfg.get("mechanism_concentration_max") == const["concentration"][0])
    check("selection and test slices use different seed bases", seeds[2] != seeds[4])

    # Membership: seeds run in order, replacements only while fewer than the cohort size are included.
    by_seed = {}
    for name, rec in b["networks"].items():
        s = int(re.search(r"\d+", name).group())
        check(f"{name}: record seed equals file name", rec.get("network_seed") == s, f"record says {rec.get('network_seed')}")
        by_seed[s] = rec
    expected, included = [], 0
    for s in cohort + replacements:
        if s in replacements and included >= len(cohort):
            break
        expected.append(s)
        rec = by_seed.get(s, {})
        included += bool(rec.get("factual_test_accuracy", 0) >= floor)
    check("network files are exactly the seeds the inclusion rule runs", sorted(by_seed) == expected, f"files {sorted(by_seed)}, expected {expected}")
    inc_seeds = [s for s in expected if by_seed.get(s, {}).get("factual_test_accuracy", 0) >= floor]
    for s in expected:
        rec = by_seed.get(s)
        if rec is None:
            continue
        acc = rec.get("factual_test_accuracy", -1)
        check(f"network {s}: included flag follows factual accuracy >= {floor}", rec.get("included") == (acc >= floor), f"accuracy {acc}")
        check(f"network {s}: factual accuracy is a share of {seeds[7]:,} examples", abs(acc * seeds[7] - round(acc * seeds[7])) < 1e-2)
    check("cohort size equals the protocol's 9 and the t quantile's degrees of freedom",
          len(inc_seeds) == len(cohort) and len(inc_seeds) - 1 == df, f"{len(inc_seeds)} included")

    analysis = b["extension"].get("analysis", {})
    check("summary included count and excluded list match the files",
          analysis.get("included") == len(inc_seeds) and analysis.get("excluded_seeds") == [s for s in expected if s not in inc_seeds])
    per_net = b["extension"].get("per_network", [])
    check("summary per_network rows follow run order", [r.get("network_seed") for r in per_net] == expected,
          f"{[r.get('network_seed') for r in per_net]}")
    summary_rows = {r.get("network_seed"): r for r in per_net}

    done = [p["network_seed"] for p in b["progress"] if p.get("step") == "network_done"]
    check("progress.jsonl closes each network once, in run order", done == expected, f"{done}")
    mlp_acc = {p["network_seed"]: p.get("factual_test_accuracy") for p in b["progress"] if p.get("step") == "mlp"}

    per = {}
    for s in inc_seeds:
        rec = by_seed[s]
        tag = f"network {s}"
        strings = {f: rec.get(f, "") for f in BIT_FIELDS}
        if not check(f"{tag}: label and correctness strings are {n_test:,} characters of 0 and 1",
                     all(len(v) == n_test and set(v) <= {"0", "1"} for v in strings.values()),
                     json.dumps({f: len(v) for f, v in strings.items()})):
            continue
        das, part = strings["das_correct"], strings["partition_correct"]
        n_das, n_part = das.count("1"), part.count("1")
        n10 = sum(1 for x, y in zip(das, part) if x == "1" and y == "0")
        n01 = sum(1 for x, y in zip(das, part) if x == "0" and y == "1")
        d = (n_das - n_part) / n_test
        check(f"{tag}: DAS test IIA equals its correctness string", abs(rec.get("das_test_iia", -1) - n_das / n_test) <= FLOAT_TOL,
              f"{n_das}/{n_test} = {n_das / n_test:.6f}, stored {rec.get('das_test_iia')}")
        check(f"{tag}: partition test IIA equals its correctness string", abs(rec.get("partition_test_iia", -1) - n_part / n_test) <= FLOAT_TOL,
              f"{n_part}/{n_test} = {n_part / n_test:.6f}, stored {rec.get('partition_test_iia')}")
        check(f"{tag}: d equals the paired count difference", abs(rec.get("difference", 99) - d) <= 2 * FLOAT_TOL, f"{d:.6f}")
        check(f"{tag}: discordant counts recount exactly", rec.get("das_only_correct") == n10 and rec.get("partition_only_correct") == n01,
              f"{n10} and {n01}")
        p = mcnemar_exact(n10, n01)
        stored_p = rec.get("mcnemar_p", -1)
        check(f"{tag}: exact McNemar p recomputes", (p < 1e-300 and stored_p < 1e-300) or abs(stored_p - p) <= 1e-9 * max(p, 1e-300),
              f"{p:.4g}")
        rots = rec.get("das_rotation_seeds", [])
        rot_ok = [r.get("rotation_seed") for r in rots] == [int(x) for x in const["rotation_seeds"]]
        best = max(rots, key=lambda r: r.get("selection_iia", -1)) if rots else {}
        check(f"{tag}: chosen rotation seed has the highest selection IIA", rot_ok and rec.get("das_chosen_rotation_seed") == best.get("rotation_seed"),
              f"chosen {rec.get('das_chosen_rotation_seed')}")
        check(f"{tag}: chosen seed's test IIA is the reported DAS test IIA", abs(best.get("test_iia", -1) - n_das / n_test) <= FLOAT_TOL)
        shares = [r.get(f) for r in rots for f in ("selection_iia", "test_iia")] + [rec.get(f) for f in (
            "partition_selection_iia", "localist_algorithm1_test_iia", "brute_force_test_iia")]
        check(f"{tag}: every other IIA is a share of {n_test:,} examples", all(isinstance(v, float) and 0 <= v <= 1
              and abs(v * n_test - round(v * n_test)) < 1e-2 for v in shares))
        v1, v2 = rec.get("partition_v1", []), rec.get("partition_v2", [])
        check(f"{tag}: partition splits the {units} neurons into {k} plus {k}",
              len(v1) == k and len(v2) == k and set(v1).isdisjoint(v2) and set(v1) | set(v2) == set(range(units)), f"{v1} | {v2}")
        c1, c2 = rec.get("concentration_v1", -1), rec.get("concentration_v2", -2)
        check(f"{tag}: V1 and V2 concentrations are equal and within [0.5, 1]", abs(c1 - c2) <= 1e-5 and 0.5 - 1e-6 <= min(c1, c2) <= 1 + 1e-6,
              f"{c1:.6f}, {c2:.6f}")
        ov = rec.get("das_top_v1_overlap_with_partition_v1", -1)
        check(f"{tag}: top-8 overlap is a multiple of 1/{k}", abs(ov * k - round(ov * k)) < 1e-9 and 0 <= ov <= 1, f"{ov}")
        check(f"{tag}: progress factual accuracy equals the record", mlp_acc.get(s) == rec.get("factual_test_accuracy"))
        stripped = {key: v for key, v in rec.items() if key not in BIT_FIELDS}
        check(f"{tag}: summary row equals the network file", summary_rows.get(s) == stripped)
        per[s] = {"das_correct": n_das, "partition_correct": n_part, "n": n_test, "d": d, "das_only": n10, "partition_only": n01,
                  "mcnemar_p": p, "min_concentration": min(c1, c2), "test_labels_sha256": sha(strings["test_labels"].encode())}

    if len(per) != len(inc_seeds) or not inc_seeds:
        check("every included network recomputed", False, f"{len(per)} of {len(inc_seeds)}")
        return checks, {}
    diffs = [per[s]["d"] for s in inc_seeds]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1))
    se = sd / math.sqrt(n)
    lower, upper = mean - t_value * se, mean + t_value * se
    if lower > const["success"][0]:
        decision = "supported"
    elif -const["tie"][0] < lower and upper < const["tie"][1]:
        decision = "tie"
    elif upper < const["contradicted"][0]:
        decision = "contradicted"
    else:
        decision = "inconclusive"
    conc = [per[s]["min_concentration"] for s in inc_seeds]
    rho = pearson(average_ranks(conc), average_ranks(diffs))
    recomputed = {
        "primary_endpoint": mean, "mean_difference": mean, "sd_difference": sd, "se_difference": se,
        "one_sided_95_lower": lower, "ci90": [lower, upper], "decision": decision, "included_networks": n,
        "networks_with_positive_difference": sum(per[s]["das_correct"] > per[s]["partition_correct"] for s in inc_seeds),
        "mean_das_test_iia": sum(per[s]["das_correct"] for s in inc_seeds) / (n * n_test),
        "mean_partition_test_iia": sum(per[s]["partition_correct"] for s in inc_seeds) / (n * n_test),
        "mean_min_concentration": sum(conc) / n,
        "networks_below_discordant_floor": sum(per[s]["das_only"] + per[s]["partition_only"] < const["discordant"][0] for s in inc_seeds),
        "lowest_discordant_pairs": min(per[s]["das_only"] + per[s]["partition_only"] for s in inc_seeds),
        "spearman_concentration_vs_difference": rho,
        "mechanism_check": "consistent" if sum(conc) / n < const["concentration"][0] else "not consistent",
        "per_network": per,
    }
    for key in ("mean_difference", "sd_difference", "se_difference", "one_sided_95_lower", "mean_das_test_iia",
                "mean_partition_test_iia", "mean_min_concentration"):
        check(f"summary {key} recomputes", abs(analysis.get(key, 99) - recomputed[key]) <= 2 * FLOAT_TOL,
              f"recomputed {recomputed[key]:.6f}, stored {analysis.get(key)}")
    ci = analysis.get("ci90", [99, 99])
    check("summary 90% interval recomputes", abs(ci[0] - lower) <= 2 * FLOAT_TOL and abs(ci[1] - upper) <= 2 * FLOAT_TOL,
          f"[{lower:.4f}, {upper:.4f}]")
    for key in ("networks_with_positive_difference", "networks_below_discordant_floor"):
        check(f"summary {key} recounts", analysis.get(key) == recomputed[key], f"{recomputed[key]}")
    check("summary decision follows the protocol's ordered rules", str(analysis.get("decision", "")).split(":")[0] == decision, decision)
    check("summary Spearman correlation recomputes (average ranks)", abs(analysis.get("spearman_concentration_vs_difference", 99) - rho) <= 1e-9,
          f"{rho:.4f}; ties in concentration {len(set(conc)) < n}, in d {len(set(diffs)) < n}")
    check("summary mechanism check follows the 0.90 rule", str(analysis.get("mechanism_check", "")).startswith(recomputed["mechanism_check"]))
    try:
        printed = json.loads(b["receipt"].get("stdout", ""))
    except ValueError:
        printed = None
    check("analysis printed into the receipt at run time equals the summary file", printed == analysis)
    return checks, recomputed


def corruptions():
    def edit_net(seed, fn):
        def apply(b):
            fn(b["networks"][f"network-{seed}.json"])
        return apply

    def flip(s, i):
        return s[:i] + ("0" if s[i] == "1" else "1") + s[i + 1:]

    def swap_files(b):
        n = b["networks"]
        n["network-2.json"], n["network-8.json"] = n["network-8.json"], n["network-2.json"]

    def reverse_das(r):
        r["das_correct"] = r["das_correct"][::-1]

    def raise_das(r):
        r["das_test_iia"] += 0.01
        r["difference"] += 0.01

    def one_example(r):
        r["partition_test_iia"] -= 1 / 12800
        r["difference"] += 1 / 12800

    def add_replacement(b):
        extra = copy.deepcopy(b["networks"]["network-9.json"])
        extra["network_seed"] = 10
        b["networks"]["network-10.json"] = extra

    def exclude(r):
        r["included"] = False

    def swap_neuron(r):
        r["partition_v1"][0], r["partition_v2"][0] = r["partition_v2"][0], r["partition_v1"][0]

    def move_neuron(r):
        r["partition_v1"].append(r["partition_v2"].pop())

    def label_flip(r):
        for f in BIT_FIELDS:
            r[f] = flip(r[f], 0)

    def protocol_edit(b):
        b["protocol_text"] = b["protocol_text"].replace("Equivalence margin for a tie: 0.02", "Equivalence margin for a tie: 0.03")

    def receipt_edit(b):
        printed = json.loads(b["receipt"]["stdout"])
        printed["mean_difference"] += 0.001
        b["receipt"]["stdout"] = json.dumps(printed)

    def summary_mean(b):
        b["extension"]["analysis"]["mean_difference"] += 0.001

    def summary_decision(b):
        b["extension"]["analysis"]["decision"] = "tie: the 90% interval lies inside the equivalence margin"

    def summary_order(b):
        b["extension"]["per_network"].reverse()

    return [
        ("reorder: reverse network 1's DAS correctness string (IIA unchanged, pairing broken)", edit_net(1, reverse_das)),
        ("reorder: swap the records of networks 2 and 8 between their files", swap_files),
        ("reorder: reverse the per_network rows in extension.json", summary_order),
        ("score change: raise network 5's DAS test IIA and d by 0.01", edit_net(5, raise_das)),
        ("score change: lower network 3's partition test IIA by one example (1/12,800)", edit_net(3, one_example)),
        ("score change: raise the summary mean difference by 0.001", summary_mean),
        ("score change: raise the mean difference printed in the run receipt by 0.001", receipt_edit),
        ("membership change: drop network-9.json from the cohort", lambda b: b["networks"].pop("network-9.json")),
        ("membership change: add replacement seed 10 although 9 networks were included", add_replacement),
        ("membership change: mark network 4 excluded", edit_net(4, exclude)),
        ("membership change: swap one neuron between network 6's partition V1 and V2", edit_net(6, swap_neuron)),
        ("membership change: move one neuron of network 7 from V2 to V1 (9 plus 7)", edit_net(7, move_neuron)),
        ("label flip: flip network 7's first test label and both correctness bits it decides", edit_net(7, label_flip)),
        ("label flip: flip one DAS correctness bit in network 1", edit_net(1, lambda r: r.update(das_correct=flip(r["das_correct"], 100)))),
        ("label flip: change the summary decision label to tie", summary_decision),
        ("hash: change the equivalence margin in PROTOCOL.md from 0.02 to 0.03", protocol_edit),
    ]


def main(run_dir="results/extension", out="results/extension-validation.json"):
    bundle = load_bundle(run_dir)
    checks, recomputed = validate(bundle)
    tests = []
    for name, fn in corruptions():
        bad = copy.deepcopy(bundle)
        fn(bad)
        failed = [c["name"] for c in validate(bad)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "first_failed_check": failed[0] if failed else ""})
    files = [f"{run_dir}/{n}" for n in sorted(bundle["networks"])] + [f"{run_dir}/extension.json", f"{run_dir}/progress.jsonl",
                                                                      "results/receipts/extension.json.gz", "results/freeze.json"]
    files += sorted(bundle["seal"]["files"])
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {rel: sha(read_bytes(rel)) for rel in dict.fromkeys(files)},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "not_checked": [
            "Whether the chosen partition and rotation are the best on the selection slice: the selection-slice correctness is not stored; the clean rerun repeats the search.",
            "A flip of test_labels alone, with both correctness strings left unchanged, changes no stored count; the clean rerun compares the regenerated labels exactly.",
            "Concentration, overlap, localist and brute-force IIAs are range and grid checked only; recomputing them needs the trained weights.",
        ],
    }
    text = json.dumps(record, indent=1)
    if out == "--dry-run":
        print(json.dumps({"passed": record["passed"], "failed": [c for c in checks if not c["ok"]],
                          "not_rejected": [t for t in tests if not t["rejected"]], "n_checks": len(checks),
                          "primary_endpoint": recomputed.get("primary_endpoint"), "decision": recomputed.get("decision")}, indent=1))
        return 0 if record["passed"] else 1
    with open(os.path.join(PKG, out), "x") as f:
        f.write(text + "\n")
    print(f"passed {record['passed']}: {sum(c['ok'] for c in checks)} of {len(checks)} checks, "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected, wrote {out}")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
