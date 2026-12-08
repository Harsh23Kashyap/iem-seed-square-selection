# Findings

Paper: Savarese, Kim, Maire, Shakhnarovich and McAllester, "Information-Theoretic Segmentation by Inpainting Error Maximization" (IEM), CVPR 2021, arXiv 2012.07287v3. Question: on Oxford 102 Flowers, does the paper's label-free choice among three initial squares (sides 44, 78, 92; keep the run with the highest inpainting error) give higher per-image IoU than the single 78 square used by the released code?

## Primary result
- Over 360 of the 1,020 Flowers test images (the first 360 ids of the 'trnid' list), selection scored a mean IoU 1.57 points below the fixed 78 square. The paired difference, selected minus fixed, was minus 1.57 points, 95% bootstrap interval minus 2.72 to minus 0.43 (10,000 resamples).
- Inconclusive at the planned precision. The protocol set a precision floor of a 95% half-width of at most 1.0 point. The realised half-width was 1.14 points, because the paired standard deviation was 11.00 points, not the 9.62 used for sizing. The sealed verdict rule returns "selection worse", since the whole interval lies below 0. We read that as a direction, not a settled effect.
- In this setup, selection did not beat the fixed square, and the target (interval above 0) was missed. The paper does not report this comparison. It is a difference in setup: a fresh reimplementation at 128 x 128, on 360 of the 1,020 test images, on CPU.

## Control beside it
- Fixed 78 square, same process, same 360 images: mean IoU 73.67. Selection: 72.10.
- Random pick among the three runs (seed 20261205): 71.67. Oracle best of three, which uses labels: 78.10.
- Each square alone: 44 gave 67.27, 78 gave 73.67, 92 gave 73.36.
- Discordant pairs: 261 of 360 images had different IoUs under the two arms. Selection was better on 117 and the fixed square on 144. That clears the minimum of 50.

## Mechanism check
- The selected run was also the IoU-best of the three on 148 of 360 images (0.411), above the one-third chance rate. The error signal carries some information.
- Selection picked the 44 square for 207 of 360 images, the 78 square for 87 and the 92 square for 66. Alone, the 44 square was the weakest at 67.27, so the error rule leans toward the smallest square. The 100-image development slice showed the same lean (60 of 100).

## Baseline fidelity
- Fixed 78 square on 100 'valid' images (not the test split): accuracy 88.80, IoU 76.56, DICE 83.74. The paper reports 88.3, 76.8 and 84.6 on the 1,020 test images. All three are inside the tolerances set before the run (4.0, 5.0 and 5.0 points).
- Lambda 0 (no regularization) gave IoU 65.55 on the same 100 images, so the paper's ordering (default above lambda 0) holds.

## Checks
- Independent validator: 13 of 13 checks passed, and 6 of 6 planted corruptions were rejected. It recomputed the primary difference from the per-image records and matched summary.json to within 1e-9. It does not recompute IoU from pixels, because no masks were saved.
- Partial clean rerun: 100 of 360 images rerun with caches disabled. Every per-image IoU, error, accuracy and DICE for all three squares matched, with a maximum gap of 0.0 against a 1e-4 tolerance. The picked square matched on 100 of 100.

## What failed
- The hypothesis (selection better than the fixed square) was not supported on 360 images.
- The precision floor was missed: half-width 1.14 against 1.0.
- A first development attempt using grouped conv2d was too slow on the shared machine and was stopped before it wrote results. Its receipt is kept in results/failed/.

## Limits
- 360 of the 1,020 Flowers test images, not all of them. The Table 1 numbers were not reproduced on the full test split.
- Phase 1 IEM on Flowers only. CUB, LSUN Car and the SegNet phase 2 were not run.
- Fresh reimplementation from the paper's equations, matched to the released defaults. It is not the authors' code.
- The validator works from saved per-image records, not from masks.
- The clean rerun covered 100 of 360 images. It did not rerun the 360-image primary mean.

## Unrun
- Clean rerun of images 101 to 360 and the 360-image primary mean. From the toolkit folder, the rerun command in CONTINUATION.md with results/rerun-clean-full and 360 in place of results/rerun-clean and 100, about 21 minutes of compute.
- Full 1,020-image Table 1 reproduction.
- The remaining 660 test images. At the observed paired SD of 11.00 points, about 465 images would be needed for a 1.0-point half-width; this is an estimate, not a measurement.
