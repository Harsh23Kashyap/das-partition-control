"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import re

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")

CLAIM_FIELDS = ("id", "text", "label", "evidence", "display_values")
NETWORK_FIELDS = (
    "network_seed", "factual_test_accuracy", "das_chosen_rotation_seed", "das_test_iia", "partition_v1", "partition_v2",
    "partition_test_iia", "difference", "das_only_correct", "partition_only_correct", "mcnemar_p", "concentration_v1",
    "das_top_v1_overlap_with_partition_v1", "localist_algorithm1_test_iia", "brute_force_test_iia",
)
STRING_FIELDS = ("das_correct", "partition_correct")
MARGIN = re.compile(r"above the (\d+\.\d+) success margin")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert load("results/rerun.json")["matched"] is True, "clean rerun did not match"
    claims = load("claims.json")["claims"]
    ext = load("results/extension/extension.json")
    networks = []
    for i, row in enumerate(ext["per_network"]):
        detail = load(f"results/extension/network-{row['network_seed']}.json")
        assert detail["network_seed"] == row["network_seed"]
        entry = {k: row[k] for k in NETWORK_FIELDS}
        entry.update({k: detail[k] for k in STRING_FIELDS})
        entry["evidence"] = f"results/extension/extension.json#/per_network/{i}"
        networks.append(entry)
    c2 = next(c for c in claims if c["id"] == "C2")
    margin = MARGIN.search(c2["text"])
    assert margin, "C2 does not state the success margin"
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in CLAIM_FIELDS} for c in claims],
        "networks": networks,
        "summary": {"mean_difference": ext["analysis"]["mean_difference"], "ci90": ext["analysis"]["ci90"], "margin": float(margin.group(1))},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
