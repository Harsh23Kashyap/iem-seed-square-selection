# Seed-square selection in IEM on Oxford 102 Flowers

[Open the study and case explorer](https://harsh23kashyap.github.io/iem-seed-square-selection/)


An independent study of "Information-Theoretic Segmentation by Inpainting Error Maximization" (IEM) by Savarese, Kim, Maire, Shakhnarovich and McAllester, CVPR 2021, arXiv 2012.07287v3. IEM segments an image without labels. It searches for the foreground mask whose two regions are hardest to inpaint from each other.

## Question

On Oxford 102 Flowers, does the paper's label-free choice among three initial squares (sides 44, 78 and 92 pixels; keep the run with the highest inpainting error) give higher per-image IoU than the single 78 square used by the released code?

## Finding

- Over 360 of the 1,020 Flowers test images (the first 360 ids of the 'trnid' list), selection scored a mean IoU of 72.10 and the fixed 78 square 73.67. The paired difference, selected minus fixed, was minus 1.57 points, 95% bootstrap interval minus 2.72 to minus 0.43 (10,000 resamples).
- The target (interval above 0) was missed. The realised half-width of 1.14 points also missed the planned precision floor of 1.0, so we report the direction ("selection worse" under the sealed rule) and not a settled effect.
- Controls on the same 360 images: random pick among the three runs 71.67; oracle best of three, which uses labels, 78.10; each square alone 67.27 (44), 73.67 (78) and 73.36 (92).
- Selection picked the 44 square on 207 of 360 images. Alone, that square was the weakest of the three.
- The paper does not report this comparison. The difference is one of setup: a fresh reimplementation at 128 x 128, on 360 of the 1,020 test images, on CPU.

## What was reproduced, extended and built

- Reproduced (actual local execution): phase 1 IEM with the fixed 78 square on 100 'valid' images gave accuracy 88.80, IoU 76.56 and DICE 83.74. The paper reports 88.3, 76.8 and 84.6 on the 1,020 test images. All three sit inside tolerances set before the run.
- Extended and measured (actual local execution, locally frozen): the three-square selection against the fixed square under a protocol sealed in `results/freeze.json` before the run.
- Checked: a separately implemented local validation passed 13 of 13 checks and rejected 6 of 6 planted corruptions. A clean rerun of 100 of the 360 images matched every per-image value (maximum gap 0.0).
- Application (locally QA checked): a static site that lets you filter the 360 images, pick one, and compare the selected square against the fixed 78 square, then export a case card. QA passed 41 of 41 checks.

## Install and run

```
cd environment && uv sync --python 3.12 --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py "$(mktemp -d)/validation.json"
```

Data: the Oxford 102 Flowers files listed in `environment/README.md`, with their sha256 values. They are not redistributed. The scripts look for them in `../../cache/datasets/oxford-flowers-102`, or in the folder named by `IEM_DATA`.

Extension run (about 21 minutes of CPU): `environment/.venv/bin/python scripts/run_extension.py <new folder>`. It refuses to start unless every sealed file matches `results/freeze.json`.

Clean rerun of the first n cohort images: `environment/.venv/bin/python -B scripts/rerun_subset.py <new folder> <n>`, then `environment/.venv/bin/python -B validate/compare_rerun.py <that folder> <output json>`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

Baseline and extension: actual local execution. Protocol: locally frozen. Validator: separately implemented local validation. Rerun: clean rerun (100 of 360 images). Site: locally QA checked, awaiting deployment.

## Limits

- 360 of the 1,020 test images. Table 1 was not reproduced on the full test split.
- Phase 1 IEM on Flowers only. CUB, LSUN Car and the phase 2 SegNet were not run.
- A reimplementation from the paper's equations, matched to the released defaults. It is not the authors' code.
- The validator works from saved per-image records, not from masks.
- The clean rerun covered 100 of 360 images and did not recompute the 360-image mean.

## Licenses and credits

Our code is under the MIT license (`LICENSE`). Data and third-party terms: `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`. The authors' repository has no license, so no code from it is included here.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
