"""Oxford 102 Flowers loader with the ReDO split convention: the 1,020-image 'trnid' list is the test split."""
import os

import numpy as np
import torch
from PIL import Image
from scipy import io

SPLIT_KEY = {"test": "trnid", "val": "valid", "train": "tstid"}


def split_ids(root, split):
    return [int(i) for i in io.loadmat(os.path.join(root, "setid.mat"))[SPLIT_KEY[split]][0]]


def _resize_crop(img, size):
    w, h = img.size
    s = size / min(w, h)
    img = img.resize((max(size, round(w * s)), max(size, round(h * s))), Image.NEAREST)
    w, h = img.size
    left, top = int(round((w - size) / 2.0)), int(round((h - size) / 2.0))
    return img.crop((left, top, left + size, top + size))


def load(root, image_id, size=128):
    img = Image.open(os.path.join(root, "jpg", "image_%05d.jpg" % image_id)).convert("RGB")
    x = np.asarray(_resize_crop(img, size), dtype=np.float32) / 255.0
    seg = np.asarray(Image.open(os.path.join(root, "segmim", "segmim_%05d.jpg" % image_id)).convert("RGB"))
    bg = (seg[:, :, 0] == 0) | (seg[:, :, 1] == 0) | (seg[:, :, 2] == 254)
    fg = Image.fromarray(((~bg) * 255).astype(np.uint8))
    g = (np.asarray(_resize_crop(fg, size), dtype=np.float32) / 255.0)
    return torch.from_numpy(x).permute(2, 0, 1) * 2 - 1, torch.from_numpy(g)[None]


def load_batch(root, ids, size=128):
    xs, gs = zip(*(load(root, i, size) for i in ids))
    return torch.stack(xs), torch.stack(gs)
