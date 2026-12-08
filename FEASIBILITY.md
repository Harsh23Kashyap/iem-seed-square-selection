# Feasibility

## Tools
- Machine: Apple M4 Pro, 14 cores, macOS 26.7.3. CPU only.
- uv 0.11.31, CPython 3.12.13.
- torch 2.5.1, numpy 2.1.3, scipy 1.14.1, pillow 11.0.0, pytest 8.3.3. Lockfile: environment/uv.lock (sha256 bdf1a03e2d8add28371af64b1d03231e535c3069bbf4cd880444e1e1fb2fe574), from environment/pyproject.toml.
- No torchvision: resize and crop are done with PIL in src/data.py to match the released transform (nearest resize of the shorter side to 128, centre crop).

## Install commands used
```
cd environment
UV_CACHE_DIR=<shared uv cache> uv lock --python 3.12
UV_CACHE_DIR=<shared uv cache> uv sync --python 3.12
```

## Pinned inputs
- Paper: arXiv 2012.07287v3, PDF sha256 f675da7674d99f601cb9e590e3194836833e23398d409a3e84a8c3b7e077129c.
- Reference code read (not shipped): https://github.com/lolemacs/iem-code at f7b66a9855276b37aa9873fcfbafbc546e93ca72.
- Data, from https://thor.robots.ox.ac.uk/flowers/102/ on 2026-12-05:
  - setid.mat, 14,989 bytes, sha256 46b8678f91fd95d3c8f4feab80d271a6c834a1dd896fe29fd3e6ad9ce5c8dccd
  - 102flowers.tgz, 344,862,509 bytes, sha256 2d01ecc807db462958cfe3d92f57a8c252b4abd240eb955770201e45f783b246
  - 102segmentations.tgz, 203,577,493 bytes, sha256 6808f69f3cdb4cd38cb54b9fdbcb126856cff40c50d519ce811ffd31936ef8c6
- Stored in the shared cache, not in the package.

## Preflight
- setid.mat lists 1,020 'trnid', 1,020 'valid' and 6,149 'tstid' ids. The 1,020-image 'trnid' list is the test split under the ReDO convention, which matches the paper's 1,020 test images. This settles one open question from the reading.
- Extraction gave 8,189 images and 8,189 masks.
- Unit tests: 11 of 11 passed (tests/test_iem.py), including a check that the banded-matrix blur equals grouped conv2d with zero padding to within 1e-5.
- The first development attempt used grouped conv2d and ran over 8 minutes on 100 images without finishing under heavy machine load; it was stopped and its receipt kept in results/failed/. A single grouped conv forward and backward on a 100 x 4 x 128 x 128 batch took 0.46 s, against 0.11 s for both banded matrix products, so the blur was rewritten as matrix products with the same numbers.
