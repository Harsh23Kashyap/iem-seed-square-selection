"""Independent validator for results/extension (written from PROTOCOL.md and the raw records; imports no producer code).

Usage: python validate/validate_extension.py [out_json]
Recomputes the primary endpoint, every reported count and mean, checks the metric identities,
the cohort membership and order, the seal hashes, and that planted corruptions are rejected.
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

from scipy import io

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "oxford-flowers-102"))
PER_IMAGE = "results/extension/per_image.json"
SUMMARY = "results/extension/summary.json"
SIDES = ("44", "78", "92")
FIXED = "78"
SEED = 20261205
N_COHORT = 360
N_BOOT = 10000
MARGIN = 0.02
PIXELS = 128 * 128
TOL = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def mean(xs):
    return math.fsum(xs) / len(xs)


def recompute(rows):
    """Endpoint per PROTOCOL.md: selected = run with highest final error; seed drives random pick then bootstrap."""
    rng = random.Random(SEED)
    pick = [max(SIDES, key=lambda s: r[s]["err"]) for r in rows]
    sel = [r[p]["iou"] for r, p in zip(rows, pick)]
    fixed = [r[FIXED]["iou"] for r in rows]
    rand = [r[rng.choice(SIDES)]["iou"] for r in rows]
    best = [max(SIDES, key=lambda s: r[s]["iou"]) for r in rows]
    diffs = [a - b for a, b in zip(sel, fixed)]
    n = len(diffs)
    boot = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(N_BOOT))
    lo, hi = boot[int(0.025 * N_BOOT)], boot[int(0.975 * N_BOOT) - 1]
    if lo > 0:
        verdict = "selection better"
    elif hi < 0:
        verdict = "selection worse"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie within margin"
    else:
        verdict = "inconclusive"
    md = mean(diffs)
    sd = math.sqrt(math.fsum((d - md) ** 2 for d in diffs) / (n - 1))
    return {
        "n": n,
        "mean_iou": {"selected": mean(sel), "fixed78": mean(fixed), "random_pick": mean(rand),
                     "oracle_best_of_3": mean([r[b]["iou"] for r, b in zip(rows, best)]),
                     **{f"side{s}": mean([r[s]["iou"] for r in rows]) for s in SIDES}},
        "primary": {"mean_diff": md, "sd_diff": sd, "ci95": [lo, hi], "verdict": verdict, "margin": MARGIN},
        "discordant": {"selected_better": sum(d > 1e-9 for d in diffs), "fixed_better": sum(d < -1e-9 for d in diffs)},
        "picked_counts": {s: pick.count(s) for s in SIDES},
        "mechanism_check_oracle_agreement": sum(p == b for p, b in zip(pick, best)) / n,
    }


def close(a, b, path=""):
    """Return a list of mismatching field paths between two nested summaries."""
    if isinstance(a, dict):
        if not isinstance(b, dict) or set(a) != set(b):
            return [path or "/"]
        return [m for k in a for m in close(a[k], b[k], f"{path}/{k}")]
    if isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            return [path]
        return [m for i, (x, y) in enumerate(zip(a, b)) for m in close(x, y, f"{path}[{i}]")]
    if isinstance(a, float) or isinstance(b, float):
        return [] if abs(a - b) <= TOL else [path]
    return [] if a == b else [path]


def validate(rows, summary, cohort, dev_ids):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    ids = [r.get("id") for r in rows]
    add("row count is 360", len(rows) == N_COHORT, f"{len(rows)} rows")
    add("ids unique", len(set(ids)) == len(ids), f"{len(set(ids))} distinct of {len(ids)}")
    add("cohort membership and order equal the first 360 'trnid' ids of setid.mat", ids == cohort,
        f"first mismatch at {next((i for i, (a, b) in enumerate(zip(ids, cohort)) if a != b), None)}")
    add("cohort shares no image with the 100-image dev slice ('valid')", not set(ids) & set(dev_ids),
        f"{len(set(ids) & set(dev_ids))} shared")
    shape_ok = all(set(r) == {"id", *SIDES} and all(set(r[s]) == {"err", "acc", "iou", "dice"} for s in SIDES) for r in rows)
    add("every row has err, acc, iou, dice for sides 44, 78, 92", shape_ok)
    if not shape_ok:
        return checks
    vals = [r[s] for r in rows for s in SIDES]
    add("acc, iou, dice in [0, 1]; err finite and positive",
        all(0 <= v[k] <= 1 for v in vals for k in ("acc", "iou", "dice")) and all(math.isfinite(v["err"]) and v["err"] > 0 for v in vals))
    # identity: dice = 2 iou / (1 + iou) holds per orientation and is monotone, so it survives the max over mask and complement
    worst = max(abs(v["dice"] - 2 * v["iou"] / (1 + v["iou"])) for v in vals)
    add("identity dice = 2 IoU / (1 + IoU) within 1e-5 (float32)", worst <= 1e-5, f"max abs gap {worst:.2e} over {len(vals)} records")
    # identity: accuracy on a 128 x 128 crop is a multiple of 1 / 16384, and at least 0.5 after the max with the complement
    worst_acc = max(abs(v["acc"] * PIXELS - round(v["acc"] * PIXELS)) for v in vals)
    add("accuracy is k / 16384 and at least 0.5", worst_acc <= 1e-3 and all(v["acc"] >= 0.5 for v in vals),
        f"max distance from a pixel count {worst_acc:.2e}")
    rec = recompute(rows)
    bad = close(rec, summary)
    add("summary.json equals the independent recomputation (floats within 1e-9)", not bad, f"mismatched fields: {bad}")
    add("discordant pairs at least 50", rec["discordant"]["selected_better"] + rec["discordant"]["fixed_better"] >= 50,
        f"{rec['discordant']['selected_better'] + rec['discordant']['fixed_better']} of {rec['n']}")
    add("picked counts sum to n", sum(rec["picked_counts"].values()) == rec["n"])
    add("CI brackets the mean difference", rec["primary"]["ci95"][0] <= rec["primary"]["mean_diff"] <= rec["primary"]["ci95"][1])
    return checks


def corruptions(rows, summary):
    out = []
    r = copy.deepcopy(rows)
    r[0], r[1] = r[1], r[0]
    out.append(("reorder: swap the first two rows", r, summary))
    r = copy.deepcopy(rows)
    r[5]["78"]["iou"] = min(1.0, r[5]["78"]["iou"] + 0.05)
    out.append(("score change: raise one fixed-78 IoU by 0.05", r, summary))
    r = copy.deepcopy(rows)
    r[10]["id"] = 1
    out.append(("membership change: replace one cohort id with image 1", r, summary))
    r = copy.deepcopy(rows)
    k = next(i for i, x in enumerate(rows) if abs(x["44"]["iou"] - x["78"]["iou"]) > 0.05)
    r[k]["44"], r[k]["78"] = r[k]["78"], r[k]["44"]
    out.append(("label flip: swap the 44 and 78 records of one image", r, summary))
    s = copy.deepcopy(summary)
    s["primary"]["verdict"] = "selection better"
    out.append(("label flip: verdict changed to selection better", rows, s))
    r = copy.deepcopy(rows)
    r[20]["92"]["err"] = r[20]["92"]["err"] + 10.0
    out.append(("score change: raise one inpainting error so the picked square changes", r, summary))
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension-validation.json")
    rows, summary = load(PER_IMAGE), load(SUMMARY)
    mat = io.loadmat(os.path.join(DATA, "setid.mat"))
    cohort = [int(i) for i in mat["trnid"][0]][:N_COHORT]
    dev_ids = [int(i) for i in mat["valid"][0]][:100]
    checks = validate(rows, summary, cohort, dev_ids)
    freeze = load("results/freeze.json")["files"]
    changed = [f for f, h in freeze.items() if sha(os.path.join(PKG, f)) != h]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not changed,
                   "detail": f"{len(freeze) - len(changed)} of {len(freeze)} match; changed: {changed}"})
    tests = []
    for name, r, s in corruptions(rows, summary):
        failed = [c["name"] for c in validate(r, s, cohort, dev_ids) if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    rec = recompute(rows)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {PER_IMAGE: sha(os.path.join(PKG, PER_IMAGE)), SUMMARY: sha(os.path.join(PKG, SUMMARY)),
                   "cache/datasets/oxford-flowers-102/setid.mat": sha(os.path.join(DATA, "setid.mat"))},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["primary"]["mean_diff"], "ci95": rec["primary"]["ci95"],
                       "verdict": rec["primary"]["verdict"], "n": rec["n"],
                       "discordant": rec["discordant"], "picked_counts": rec["picked_counts"],
                       "oracle_agreement": rec["mechanism_check_oracle_agreement"]},
        "scope": "per-image records only; no masks were saved, so IoU itself is checked through identities, not recomputed from pixels",
    }
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}))


if __name__ == "__main__":
    main()
