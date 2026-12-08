"""Inpainting Error Maximization (Savarese et al., CVPR 2021), reimplemented from the paper's equations.

Eq. 6 inpainter, Eq. 7 normalized inpainting error, Eq. 9 boundary-only updates, Eq. 10 regularizer,
and the 3 x 3 majority smoothing of Section 3.2.
"""
import torch
import torch.nn.functional as F


def gaussian_kernel_1d(sigma, size):
    r = torch.arange(size, dtype=torch.float32) - (size - 1) / 2
    k = torch.exp(-0.5 * r ** 2 / sigma ** 2)
    return k / k.sum()


def band_matrix(k, n):
    """n x n matrix A with A @ v equal to a zero-padded 1D convolution of v with the odd-length kernel k."""
    r = k.numel() // 2
    a = torch.zeros(n, n)
    for off in range(-r, r + 1):
        a += torch.diag(torch.full((n - abs(off),), float(k[off + r])), off)
    return a


def blur(u, k, reps):
    """Separable Gaussian blur on every channel, repeated `reps` times (two 11-tap passes approximate a 21 x 21 kernel).

    Written as banded matrix products: the same numbers as grouped conv2d with zero padding, and several times faster on CPU.
    """
    ah = band_matrix(k, u.shape[-2])
    aw = band_matrix(k, u.shape[-1])
    for _ in range(reps):
        u = ah @ u @ aw.T
    return u


def inpaint(x, m, k, reps):
    """psi_K(X, M) = (K * (X M)) / (K * M): predicts every pixel from the pixels where m is 1."""
    u = torch.cat((x * m, m), 1)
    eps = u.sum((2, 3), keepdim=True) * 1e-8
    u = blur(u, k, reps) + eps
    return u[:, :-1] / u[:, -1:]


def inpainting_error(x, m, k, reps):
    """Normalized inpainting error H(F|B)/|M| + H(B|F)/|1-M| per image (2 - C(F, B) up to the l1 model)."""
    pred_fg = inpaint(x, 1 - m, k, reps)
    pred_bg = inpaint(x, m, k, reps)
    e_fg = (m * (x - pred_fg).abs()).mean(1).sum((1, 2))
    e_bg = ((1 - m) * (x - pred_bg).abs()).mean(1).sum((1, 2))
    return e_fg / m.sum((1, 2, 3)) + e_bg / (1 - m).sum((1, 2, 3))


def region_deviation(x, m):
    """Sum of squared deviations from each region's mean colour (the Eq. 10 regularizer)."""
    mu_f = (x * m).sum((2, 3), keepdim=True) / m.sum((2, 3), keepdim=True)
    mu_b = (x * (1 - m)).sum((2, 3), keepdim=True) / (1 - m).sum((2, 3), keepdim=True)
    return (m * (x - mu_f) ** 2).sum((1, 2, 3)) + ((1 - m) * (x - mu_b) ** 2).sum((1, 2, 3))


_LAPLACE = torch.tensor([[0.0, -1.0, 0.0], [-1.0, 4.0, -1.0], [0.0, -1.0, 0.0]]).view(1, 1, 3, 3)


def boundary(m):
    """Pixels with a 4-neighbour of the other label, on either side of the mask edge."""
    inner = F.conv2d(m, _LAPLACE, padding=1) >= 0.5
    outer = F.conv2d(1 - m, _LAPLACE, padding=1) >= 0.5
    return inner | outer


def square_init(n, size, side):
    m = torch.zeros(n, 1, size, size)
    a = (size - side) // 2
    m[:, :, a:a + side, a:a + side] = 1.0
    return m


def run_iem(x, init_side=78, iters=150, lam=0.001, sigma=5.0, ksize=11, reps=2, smooth=True, boundary_only=True):
    """Greedy IEM. x is (N, 3, H, W) in [-1, 1]. Returns the final binary masks and their unregularized inpainting error."""
    n, _, h, _ = x.shape
    k = gaussian_kernel_1d(sigma, ksize)
    m = square_init(n, h, init_side)
    for _ in range(iters):
        m.requires_grad_(True)
        obj = inpainting_error(x, m, k, reps) - lam * region_deviation(x, m)
        (grad,) = torch.autograd.grad(obj.sum(), m)
        with torch.no_grad():
            m = m.detach()
            upd = grad != 0
            if boundary_only:
                upd = upd & boundary(m)
            m[upd] = (grad[upd] > 0).float()
            if smooth:
                m = (F.avg_pool2d(m, 3, 1, 1, divisor_override=1) >= 4).float()
    with torch.no_grad():
        err = inpainting_error(x, m, k, reps)
    return m, err


def scores(mask, gt):
    """Per-image accuracy, foreground IoU and DICE, each the max over the mask and its complement (released metric)."""
    out = {}
    p = (mask >= 0.5).float()
    g = gt.float()
    for name, pred in (("pos", p), ("neg", 1 - p)):
        inter = (pred * g).sum((1, 2, 3))
        union = ((pred + g) >= 1).float().sum((1, 2, 3))
        out[name] = {
            "acc": (pred == g).float().mean((1, 2, 3)),
            "iou": inter / union.clamp(min=1),
            "dice": 2 * inter / (pred.sum((1, 2, 3)) + g.sum((1, 2, 3))).clamp(min=1),
        }
    return {k: torch.maximum(out["pos"][k], out["neg"][k]) for k in ("acc", "iou", "dice")}
