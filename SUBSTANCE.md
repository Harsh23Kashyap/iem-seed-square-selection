# Substance

## What an expert learns
On 360 Flowers test images, a fresh IEM reimplementation scored 1.57 IoU points lower when it picked among the 44, 78 and 92 squares by highest inpainting error than with the fixed 78 square (95% interval minus 2.72 to minus 0.43), because the rule picked the weakest square, 44, for 207 of 360 images.

## Strongest objection
This is a reimplementation at 128 x 128 on 360 of the 1,020 test images, not the authors' code on the full split. The interval half-width (1.14) misses the pre-set 1.0 floor, so the size of the gap, and possibly its sign under the authors' exact setup, is not settled.

## Auditor verdict
Accept. All 10 claims in claims.json resolve to their evidence (JSON pointers read back to the stated values; the fidelity numbers match the BASELINE_FIDELITY.md table), the independent validator passed 13 of 13 checks and rejected 6 of 6 planted corruptions, and a clean rerun of 100 of 360 images matched to a gap of 0.0. The result is narrow and the page and email state the limits (reimplementation, 128 x 128, 360 of 1,020 images, half-width 1.14 against the 1.0 floor), so it is accepted as a stated setup difference, not as a finding about the authors' code.
