"""Check an exported case card against the projected site data and the saved per-image record. Exit 1 on any mismatch.

Usage, from the package folder: python3 website/tools/check_export.py <case-card.json>
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
SIDES = ("44", "78", "92")


def site_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(HERE, "..", rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def main(path):
    card = json.load(open(path))
    data = site_data()
    problems = []
    if card.get("schema") != 1:
        problems.append("schema is not 1")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    src = os.path.join(PKG, card.get("source", ""))
    if not os.path.isfile(src) or hashlib.sha256(open(src, "rb").read()).hexdigest() != card.get("source_sha256"):
        problems.append("source file missing or its sha256 differs")
    else:
        rows = {r["id"]: r for r in json.load(open(src))}
        row = rows.get(card.get("case_id"))
        if row is None:
            problems.append(f"case {card.get('case_id')} not in the saved record")
        else:
            for s in SIDES:
                for k in ("err", "iou", "dice", "acc"):
                    if card["squares"][s][k] != row[s][k]:
                        problems.append(f"square {s} {k} differs from the saved record")
            pick = max(SIDES, key=lambda s: row[s]["err"])
            best = max(SIDES, key=lambda s: row[s]["iou"])
            if card.get("rule_pick") != pick:
                problems.append("rule_pick is not the highest-error square")
            if card.get("iou_best") != best:
                problems.append("iou_best is not the highest-IoU square")
            if abs(card.get("selection_minus_fixed_iou", 1e9) - (row[pick]["iou"] - row["78"]["iou"])) > 1e-12:
                problems.append("selection_minus_fixed_iou differs")
    for p in problems:
        print("FAIL", p)
    print("case card", "FAIL" if problems else "PASS", f"case {card.get('case_id')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
