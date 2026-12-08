import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

DATA = os.environ.get("IEM_DATA", os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "oxford-flowers-102")))
INIT_SIDES = (44, 78, 92)
FIXED_SIDE = 78


def write_once(path, obj):
    from prt.integrity import open_new
    with open_new(path) as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def run_inits(x, gt, sides, **kw):
    """Run IEM once per initial square; return per-image rows with every init's error and scores."""
    import iem
    per = {}
    for s in sides:
        m, err = iem.run_iem(x, init_side=s, **kw)
        sc = iem.scores(m, gt)
        per[s] = {"err": err.tolist(), **{k: v.tolist() for k, v in sc.items()}}
    return per
