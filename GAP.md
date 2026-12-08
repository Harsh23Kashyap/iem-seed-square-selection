# Gap: Information-Theoretic Segmentation by Inpainting Error Maximization

## Demonstrated
- The paper segments each image into foreground and background with no training, by greedily growing or shrinking a binary mask so that a fixed Gaussian inpainter predicts each region badly from the other (Eq. 7 objective, Eq. 9 boundary updates, Eq. 10 regularizer).
- On the 1,020 Flowers test images (ReDO split), IEM reports accuracy 88.3, IoU 76.8 and DICE 84.6 (Table 1), above GrabCut (69.2 IoU) and ReDO (76.4 IoU).
- Table 4 ablates the parts on Flowers IoU: no regularizer 68.0, no smoothing 75.7, unrestricted updates 76.6, against 76.8 for the default.
- Assumptions: foreground and background are close to independent at the pixel level, and a weak local inpainter is enough. Flowers ground truth is itself produced by an automatic segmenter.

## Reproducible here
- The phase 1 method on Flowers at 128 x 128, on CPU, with a fresh reimplementation (the author code has no license and stays private). No training is involved.
- Not reproducible here in the time box: the IEM+SegNet phase 2 (needs network training on 8,000 masks), CUB and LSUN Car.

## Weakness
- Section 3.2 says three square initializations (sides 44, 78 and 92) are each run and the one with the highest inpainting error is kept. The released code runs one 78-pixel square. The paper never reports how much the label-free choice adds over a single square, so it is unknown whether the inpainting error is a usable model-selection signal across runs.
- The result rests on one fixed inpainter scale (sigma 5) and lambda 0.001 chosen on the same data family.

## Prior work
- The paper itself introduces the three-square selection and reports only the combined result. No later paper was searched at quick depth.
- ReDO (Chen et al., NeurIPS 2019) is the closest method compared in the reading; it learns a generator and does not do per-image selection.
- Appendix D shows a stronger trained inpainter makes IEM worse (CUB IoU 40.3 against 52.2), which is evidence that the objective and segmentation quality can come apart.

## Outcomes
- Useful: selecting by inpainting error raises mean per-image IoU over the fixed 78 square, with the paired 95% interval above zero.
- Tie: the paired 95% interval for the IoU difference lies inside plus or minus 2.0 IoU points; the extra two runs per image buy nothing.
- Failure: the interval lies below zero, meaning the highest-error mask is worse than the fixed square and the objective misleads selection.
- Inconclusive: the interval crosses a margin bound without settling any of the above.
