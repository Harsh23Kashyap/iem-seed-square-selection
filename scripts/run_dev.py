"""Pre-seal development run on the first N images of the 'val' split: baseline fidelity and the power check.

Usage: python scripts/run_dev.py <out_dir> [--n 100]
"""
import argparse
import os
import time

import torch

from common import DATA, INIT_SIDES, run_inits, write_once

import data
import iem

ap = argparse.ArgumentParser()
ap.add_argument("out_dir")
ap.add_argument("--n", type=int, default=100)
a = ap.parse_args()
if os.path.exists(a.out_dir):
    raise SystemExit(f"refusing to overwrite {a.out_dir}")
torch.set_num_threads(max(1, os.cpu_count() // 2))

ids = data.split_ids(DATA, "val")[: a.n]
x, gt = data.load_batch(DATA, ids)
t0 = time.time()
per = run_inits(x, gt, INIT_SIDES)
t_inits = time.time() - t0
m0, _ = iem.run_iem(x, init_side=78, lam=0.0)
lam0 = {k: v.tolist() for k, v in iem.scores(m0, gt).items()}
write_once(os.path.join(a.out_dir, "dev.json"), {
    "split": "val", "ids": ids, "inits": {str(s): v for s, v in per.items()}, "lam0_side78": lam0,
    "seconds_three_inits": round(t_inits, 1), "seconds_total": round(time.time() - t0, 1),
})
print("done", len(ids), round(time.time() - t0, 1))
