"""Compare a clean rerun folder with results/extension under the PROTOCOL.md rerun rule.

Usage: python validate/compare_rerun.py <rerun_dir> <out_json>
Rule: every per-image IoU and error within 1e-4 and the same picked square for every image; timings excluded.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIDES = ("44", "78", "92")
TOL = 1e-4


def main():
    rerun_dir, out = sys.argv[1], sys.argv[2]
    orig = json.load(open(os.path.join(PKG, "results/extension/per_image.json")))
    new = json.load(open(os.path.join(rerun_dir, "per_image.json")))
    diffs, max_gap = [], 0.0
    if [r["id"] for r in new] != [r["id"] for r in orig[:len(new)]]:
        diffs.append("rerun ids are not the first rows of the original cohort, in order")
    for a, b in zip(orig, new):
        for s in SIDES:
            for k in ("iou", "err", "acc", "dice"):
                gap = abs(a[s][k] - b[s][k])
                max_gap = max(max_gap, gap)
                if gap > TOL:
                    diffs.append(f"id {a['id']} side {s} {k}: {a[s][k]} vs {b[s][k]}")
        pa, pb = (max(SIDES, key=lambda s: r[s]["err"]) for r in (a, b))
        if pa != pb:
            diffs.append(f"id {a['id']} picked {pa} vs {pb}")
    rec = {
        "label": "clean rerun, partial: first %d of 360 cohort images" % len(new),
        "environment": "same locked environment/.venv (no new build); python -B, PYTHONDONTWRITEBYTECODE=1, empty PYTHONPYCACHEPREFIX and TORCH_HOME",
        "commands": [
            "from the toolkit folder: python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<pkg>/private/rerun-empty-pycache "
            "TORCH_HOME=<pkg>/private/rerun-empty-torch <pkg>/environment/.venv/bin/python -B <pkg>/scripts/receipt.py <pkg>/results/receipts/rerun-clean.json.gz -- "
            "/usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<pkg>/private/rerun-empty-pycache "
            "<pkg>/environment/.venv/bin/python -B <pkg>/scripts/rerun_subset.py <pkg>/results/rerun-clean 100",
            "python -B validate/compare_rerun.py results/rerun-clean results/rerun.json",
        ],
        "compared": ["per_image[0:%d].{44,78,92}.{iou,err,acc,dice}" % len(new), "picked square per image"],
        "excluded_fields": ["timings (progress.jsonl seconds)", "summary.json (bootstrap and random pick depend on n, so a partial run's summary is not comparable)"],
        "tolerances": {"per-image fields": TOL, "picked square": "exact"},
        "n_compared": len(new),
        "max_abs_gap": max_gap,
        "matched": not diffs,
        "differences": diffs[:50],
        "not_rerun": "images 101 to 360 and the primary mean difference over 360; time box",
    }
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": rec["matched"], "n": len(new), "max_abs_gap": max_gap, "n_diffs": len(diffs)}))


if __name__ == "__main__":
    main()
