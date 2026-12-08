"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
SIDES = ("44", "78", "92")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim id sets differ")
    src_path = os.path.join(PKG, data["cases_source"])
    if hashlib.sha256(open(src_path, "rb").read()).hexdigest() != data["cases_source_sha256"]:
        problems.append("per_image.json hash differs from the projected one")
    rows = {r["id"]: r for r in json.load(open(src_path))}
    if len(rows) != len(data["cases"]):
        problems.append(f"case count {len(data['cases'])} != {len(rows)}")
    for case in data["cases"]:
        r = rows.get(case["id"])
        if r is None:
            problems.append(f"case {case['id']} not in per_image.json")
            continue
        for s in SIDES:
            for k in ("err", "iou", "dice", "acc"):
                if case["squares"][s][k] != r[s][k]:
                    problems.append(f"case {case['id']} square {s} {k} differs")
        if case["pick"] != max(SIDES, key=lambda s: r[s]["err"]) or case["best"] != max(SIDES, key=lambda s: r[s]["iou"]):
            problems.append(f"case {case['id']} pick or best differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems[:20]:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
