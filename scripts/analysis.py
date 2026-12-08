"""Paired analysis of selected-by-error IoU against fixed-square IoU, per image."""
import math
import statistics

SIDES = ("44", "78", "92")
FIXED = "78"
MARGIN = 0.02


def select(row):
    return max(SIDES, key=lambda s: row[s]["err"])


def paired_ci(diffs, rng, n_boot=10000):
    n = len(diffs)
    means = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return means[int(0.025 * n_boot)], means[int(0.975 * n_boot) - 1]


def summarize(rows, rng):
    sel = [r[select(r)]["iou"] for r in rows]
    fixed = [r[FIXED]["iou"] for r in rows]
    rand = [r[rng.choice(SIDES)]["iou"] for r in rows]
    oracle = [max(r[s]["iou"] for s in SIDES) for r in rows]
    d = [a - b for a, b in zip(sel, fixed)]
    lo, hi = paired_ci(d, rng)
    if lo > 0:
        verdict = "selection better"
    elif hi < 0:
        verdict = "selection worse"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie within margin"
    else:
        verdict = "inconclusive"
    picked = [select(r) for r in rows]
    return {
        "n": len(rows),
        "mean_iou": {"selected": statistics.mean(sel), "fixed78": statistics.mean(fixed),
                     "random_pick": statistics.mean(rand), "oracle_best_of_3": statistics.mean(oracle),
                     **{f"side{s}": statistics.mean(r[s]["iou"] for r in rows) for s in SIDES}},
        "primary": {"mean_diff": statistics.mean(d), "sd_diff": statistics.stdev(d), "ci95": [lo, hi],
                    "verdict": verdict, "margin": MARGIN},
        "discordant": {"selected_better": sum(x > 1e-9 for x in d), "fixed_better": sum(x < -1e-9 for x in d)},
        "picked_counts": {s: picked.count(s) for s in SIDES},
        "mechanism_check_oracle_agreement": sum(select(r) == max(SIDES, key=lambda s: r[s]["iou"]) for r in rows) / len(rows),
    }


def n_for_halfwidth(sd, halfwidth, z=1.96):
    return math.ceil((z * sd / halfwidth) ** 2)
