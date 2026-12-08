# Environment

Python 3.12 with uv. The lockfile is `uv.lock` next to `pyproject.toml` (torch 2.5.1, numpy 2.1.3, scipy 1.14.1, pillow 11.0.0, pytest 8.3.3).

## Fresh machine
```
cd environment
uv sync --python 3.12 --frozen
```

## Data
Oxford 102 Category Flower Dataset (Nilsback and Zisserman), https://www.robots.ox.ac.uk/~vgg/data/flowers/102/ (redirects to https://thor.robots.ox.ac.uk/flowers/102/). The page states no license, so the files are not redistributed. Download into one folder and extract both archives there:

| file | bytes | sha256 |
|---|---|---|
| setid.mat | 14989 | 46b8678f91fd95d3c8f4feab80d271a6c834a1dd896fe29fd3e6ad9ce5c8dccd |
| 102flowers.tgz | 344862509 | 2d01ecc807db462958cfe3d92f57a8c252b4abd240eb955770201e45f783b246 |
| 102segmentations.tgz | 203577493 | 6808f69f3cdb4cd38cb54b9fdbcb126856cff40c50d519ce811ffd31936ef8c6 |

Extraction gives `jpg/` (8,189 images) and `segmim/` (8,189 masks). Point the scripts at the folder with `IEM_DATA=<folder>`; the default is the shared cache path `../../cache/datasets/oxford-flowers-102` relative to the package.

## Commands
```
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_dev.py results/dev --n 100
environment/.venv/bin/python scripts/run_extension.py results/extension
```
`run_extension.py` refuses to start unless `results/freeze.json` matches every sealed file, and refuses to write into an existing output folder.
