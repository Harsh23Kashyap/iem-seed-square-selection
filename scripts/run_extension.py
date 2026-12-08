"""Sealed run: label-free selection among three initial squares against the fixed 78-pixel square, on the evaluation cohort.

Usage: python scripts/run_extension.py <out_dir>
"""
import argparse
import os
import random
import time

import torch

from common import DATA, INIT_SIDES, PKG, run_inits, write_once

import analysis
import data
from prt.integrity import append_progress, check_seal

COHORT_N = 360
SEED = 20261205
BATCH = 100


def cohort_ids():
    return data.split_ids(DATA, "test")[:COHORT_N]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    a = ap.parse_args(argv)
    changed = check_seal(PKG)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    if os.path.exists(a.out_dir):
        raise SystemExit(f"refusing to overwrite {a.out_dir}")
    os.makedirs(a.out_dir)
    torch.set_num_threads(max(1, os.cpu_count() // 2))
    ids = cohort_ids()
    rows = []
    t0 = time.time()
    for b in range(0, len(ids), BATCH):
        chunk = ids[b:b + BATCH]
        x, gt = data.load_batch(DATA, chunk)
        per = run_inits(x, gt, INIT_SIDES)
        for j, i in enumerate(chunk):
            rows.append({"id": i, **{str(s): {k: per[s][k][j] for k in per[s]} for s in INIT_SIDES}})
        append_progress(os.path.join(a.out_dir, "progress.jsonl"), {"done": len(rows), "seconds": round(time.time() - t0, 1)})
    write_once(os.path.join(a.out_dir, "per_image.json"), rows)
    write_once(os.path.join(a.out_dir, "summary.json"), analysis.summarize(rows, random.Random(SEED)))


if __name__ == "__main__":
    main()
