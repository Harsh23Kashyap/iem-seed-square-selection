# Baseline fidelity

Written 2026-12-05 before the baseline ran. The Verdict section is filled after the run.

## Reported
- Table 1 (page 6), IEM on the 1,020 Flowers test images (ReDO split, setid.mat 'trnid'): accuracy 88.3, IoU 76.8, DICE 84.6.
- Table 4 (page 12), Flowers IoU ablation: default 76.8, no regularization (lambda 0) 68.0. The reported ordering is default above lambda 0 by 8.8 IoU points.
- The authors release code but no masks, logs or checkpoints, so there are no released outputs to replay.

## Ours
- Code: fresh reimplementation in src/iem.py from the paper's equations, with settings matched to the released defaults: 128 x 128 nearest resize and centre crop, 150 iterations, sigma 5, 11-tap separable kernel applied twice, lambda 0.001, boundary-only updates, 3 x 3 sum of at least 4 smoothing, metric is the per-image max over mask and complement.
- Initialization: one centred 78-pixel square (the released code), not the paper's three-square selection. The other two squares are also run on the same slice for the power check, but the fidelity comparison uses the 78 square.
- Slice: the first 100 images of the 'valid' list in setid.mat (1,020 images in that list), not the test split. This keeps every test image unseen before the seal. The ground truth comes from the same automatic segmenter.
- Hardware: CPU (Apple silicon), torch 2.5.1, float32.

## Tolerance
- Mean IoU on the 100-image slice within 76.8 plus or minus 5.0 points. Reason: with a per-image IoU standard deviation near 15 to 20 points, the standard error of a 100-image mean is about 1.5 to 2.0 points, and the slice is from a different split, so 5.0 allows about 2.5 standard errors plus a split shift.
- Mean accuracy within 88.3 plus or minus 4.0, mean DICE within 84.6 plus or minus 5.0.
- Ordering: mean IoU of the default above the lambda 0 run on the same 100 images.

## Verdict
Within tolerance on every stated check (actual local execution, 2026-12-05, receipt results/receipts/dev-run-2.json.gz, outputs results/dev/dev.json).

| measure, 100 val images, 78 square | ours | reported (1,020 test images) | tolerance | inside |
|---|---|---|---|---|
| accuracy | 88.80 | 88.3 | 4.0 | yes |
| IoU | 76.56 | 76.8 | 5.0 | yes |
| DICE | 83.74 | 84.6 | 5.0 | yes |

- Ordering: default IoU 76.56 against lambda 0 IoU 65.55 on the same 100 images, a paired gap of 11.0 points (standard error 1.35). The paper reports a gap of 8.8 points on the test split. The ordering holds; the gap size is not part of the tolerance.
- Runtime: the three squares took 386.9 s for 100 images and the whole run 527.0 s, on a shared machine with a load average between 30 and 50.
- An earlier attempt with grouped conv2d was stopped before it wrote results; its receipt is in results/failed/.
- The per-image IoU standard deviation on the slice was 23.6 points, above the 15 to 20 assumed when the tolerance was set; the tolerance was not changed after the run.
- Limits: the slice is 100 of 1,020 images from the validation list, not the test list, so this is a fidelity check, not a reproduction of the Table 1 number.
