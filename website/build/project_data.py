"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SIDES = ("44", "78", "92")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    """Inputs under cache/ live in the shared download cache beside the projects folder."""
    local = os.path.join(PKG, rel)
    if os.path.exists(local) or not rel.startswith("cache/"):
        return local
    return os.path.join(PKG, "..", "..", rel)


def case_rows():
    rows = json.load(open(os.path.join(PKG, "results", "extension", "per_image.json")))
    out = []
    for r in rows:
        pick = max(SIDES, key=lambda s: r[s]["err"])
        best = max(SIDES, key=lambda s: r[s]["iou"])
        out.append({"id": r["id"], "pick": pick, "best": best,
                    "squares": {s: {"err": r[s]["err"], "iou": r[s]["iou"], "dice": r[s]["dice"], "acc": r[s]["acc"]} for s in SIDES}})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "cases": case_rows(),
            "cases_source": "results/extension/per_image.json",
            "cases_source_sha256": sha256(os.path.join(PKG, "results", "extension", "per_image.json"))}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
