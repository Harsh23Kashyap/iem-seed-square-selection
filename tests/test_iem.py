import json
import os
import random
import subprocess
import sys

import pytest
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analysis  # noqa: E402
import iem  # noqa: E402


def two_region_image(n=2, size=64):
    gt = torch.zeros(n, 1, size, size)
    gt[:, :, 20:50, 14:44] = 1
    x = torch.where(gt.bool(), torch.tensor(0.6), torch.tensor(-0.6)).repeat(1, 3, 1, 1)
    x = x + 0.05 * torch.randn(x.shape, generator=torch.Generator().manual_seed(0))
    return x, gt


def test_iem_recovers_contrast_square():
    x, gt = two_region_image()
    m, err = iem.run_iem(x, init_side=30, iters=60)
    assert iem.scores(m, gt)["iou"].min().item() > 0.9
    assert err.shape == (2,)


def test_true_mask_has_higher_error_than_offset_mask():
    x, gt = two_region_image()
    k = iem.gaussian_kernel_1d(5.0, 11)
    shifted = torch.roll(gt, shifts=12, dims=3)
    assert (iem.inpainting_error(x, gt, k, 2) > iem.inpainting_error(x, shifted, k, 2)).all()


def test_scores_take_complement_max():
    gt = torch.zeros(1, 1, 8, 8)
    gt[:, :, :4] = 1
    s = iem.scores(1 - gt, gt)
    assert s["iou"].item() == pytest.approx(1.0)
    assert s["acc"].item() == pytest.approx(1.0)
    assert s["dice"].item() == pytest.approx(1.0)


def test_boundary_is_ring():
    m = iem.square_init(1, 10, 4)
    b = iem.boundary(m)
    assert not bool(b[0, 0, 4, 4])
    assert bool(b[0, 0, 3, 3]) and bool(b[0, 0, 2, 3])
    assert not bool(b[0, 0, 1, 1])


def test_square_init_sizes():
    for side in (44, 78, 92):
        assert iem.square_init(1, 128, side).sum().item() == side * side


def fake_rows():
    rows = []
    for i in range(50):
        rows.append({"id": i, "44": {"err": 0.1, "iou": 0.5}, "78": {"err": 0.3, "iou": 0.7}, "92": {"err": 0.2, "iou": 0.6}})
    return rows


def test_selection_picks_max_error_and_ties():
    rows = fake_rows()
    assert analysis.select(rows[0]) == "78"
    s = analysis.summarize(rows, random.Random(0))
    assert s["primary"]["mean_diff"] == pytest.approx(0.0)
    assert s["primary"]["verdict"] == "tie within margin"
    assert s["mechanism_check_oracle_agreement"] == 1.0


def test_selection_better_detected():
    rows = fake_rows()
    for r in rows:
        r["92"]["err"] = 0.9
        r["92"]["iou"] = 0.8 + random.Random(r["id"]).random() * 0.01
    s = analysis.summarize(rows, random.Random(0))
    assert s["primary"]["verdict"] == "selection better"


def test_n_for_halfwidth():
    assert analysis.n_for_halfwidth(0.1, 0.01) == 385


def test_extension_runner_refuses_without_valid_seal(tmp_path):
    env = dict(os.environ, IEM_DATA=str(tmp_path))
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), str(tmp_path / "out")],
                       capture_output=True, text=True, env=env, cwd=PKG)
    freeze = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(freeze):
        assert r.returncode != 0
    else:
        with open(freeze) as f:
            json.load(f)
        assert r.returncode != 0
    assert not (tmp_path / "out" / "summary.json").exists()


def test_extension_runner_refuses_existing_out(tmp_path):
    sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
    import run_extension
    from prt import integrity
    out = tmp_path / "out"
    out.mkdir()
    if os.path.exists(os.path.join(PKG, "results", "freeze.json")) and not integrity.check_seal(PKG):
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            run_extension.main([str(out)])
    else:
        with pytest.raises((SystemExit, FileNotFoundError)):
            run_extension.main([str(out)])


def test_blur_matches_grouped_conv():
    k = iem.gaussian_kernel_1d(5.0, 11)
    u = torch.randn(2, 4, 32, 40, generator=torch.Generator().manual_seed(1))
    ref = u
    for _ in range(2):
        ref = F.conv2d(ref, k.view(1, 1, -1, 1).repeat(4, 1, 1, 1), padding=(5, 0), groups=4)
        ref = F.conv2d(ref, k.view(1, 1, 1, -1).repeat(4, 1, 1, 1), padding=(0, 5), groups=4)
    assert torch.allclose(iem.blur(u, k, 2), ref, atol=1e-5)
