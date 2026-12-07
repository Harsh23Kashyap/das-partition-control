"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import html
import json
import os
import re
import sys

sys.dont_write_bytecode = True  # no __pycache__ beside the build scripts
from project_data import CLAIM_FIELDS, NETWORK_FIELDS, STRING_FIELDS, build

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    expected = build()
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in CLAIM_FIELDS):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    ext = json.load(open(os.path.join(PKG, "results/extension/extension.json")))
    if len(data["networks"]) != len(ext["per_network"]):
        problems.append("network count differs from extension.json")
    for i, (row, src) in enumerate(zip(data["networks"], ext["per_network"])):
        for k in NETWORK_FIELDS:
            if row[k] != src[k]:
                problems.append(f"network {i + 1}: {k} differs from extension.json")
        detail = json.load(open(os.path.join(PKG, f"results/extension/network-{src['network_seed']}.json")))
        for k in STRING_FIELDS:
            if row[k] != detail[k]:
                problems.append(f"network {i + 1}: {k} differs from network-{src['network_seed']}.json")
        if row["evidence"] != f"results/extension/extension.json#/per_network/{i}":
            problems.append(f"network {i + 1}: evidence pointer is wrong")
    if data["summary"] != expected["summary"]:
        problems.append("summary differs from extension.json analysis or the C2 margin")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    if data["data_sha256"] != expected["data_sha256"]:
        problems.append("dist/data.json is not the current projection")
    page = open(os.path.join(os.path.dirname(DIST), "index.html"), encoding="utf-8").read()
    placed = re.findall(r'data-claim="(C\d+)"><span class="ctext">(.*?)</span> <span class="cid">(.*?)</span>', page, re.S)
    for cid, text, tag in placed:
        src = claims.get(cid)
        if not src or html.unescape(text) != src["text"] or html.unescape(tag) != f"{cid}, {src['label']}":
            problems.append(f"index.html: claim {cid} text or label differs from claims.json")
    if sorted(c for c, _, _ in placed) != sorted(claims):
        problems.append("index.html does not place every claim exactly once")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
