# Ideas

## Candidates
1. Label-free initialization selection. Run IEM from the paper's three centred squares (sides 44, 78, 92), keep the mask with the highest final inpainting error, and compare its IoU with the single 78 square of the released code, image by image. Mechanism: if the objective tracks segmentation quality across runs, selection should pick the better mask more often than chance.
2. Colour space of the inpainting error. Compute the l1 inpainting error in CIELAB instead of RGB. Section 4.4 says Flowers success comes from colour contrast, so a perceptual space could sharpen the signal. Needs one more design choice (channel weights) that the paper does not fix.
3. Inpainter scale sweep. Vary sigma over 2.5, 5 and 10. The README reports IoU 0.771 with sigma 2.5 at half resolution, so the scale may matter by under one point.

## Novelty check
- Not searched (quick depth).
- Closest paper already met in the reading: the IEM paper itself, which uses three-square selection in Section 3.2 but reports no comparison against a single square. For candidate 2 the closest is the same paper's Appendix D, which changes the inpainter but not the colour space.

## Chosen hypothesis
- Candidate 1. Hypothesis: on Flowers, choosing among the three initial squares by highest final unregularized inpainting error gives a higher mean per-image IoU than the fixed 78 square.
- Mechanism check: the fraction of images where the error-selected init is also the IoU-best of the three (oracle agreement). Chance is 1 in 3 when the three IoUs differ.
- Outcomes that can be told apart: selection better (paired interval above zero and oracle agreement above one third), tie (interval within plus or minus 2.0 IoU points), selection worse (interval below zero), inconclusive otherwise.
