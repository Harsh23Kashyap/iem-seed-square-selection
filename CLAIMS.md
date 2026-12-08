# Claims

Every sentence and number intended for the site or the email. Evidence pointers are relative to the package folder.

## C1
- Text: Over 360 of the 1,020 Flowers test images, choosing among three initial squares by inpainting error scored 1.57 IoU points below the fixed 78 square (95% interval minus 2.72 to minus 0.43).
- Label: actual local execution, independently validated
- Evidence: results/extension/summary.json#/primary/mean_diff, results/extension/summary.json#/primary/ci95, results/extension-validation.json#/recomputed, results/receipts/extension-run.json.gz
- Display values: 360, 1,020, 1.57, 95%, 2.72, 0.43, 78

## C2
- Text: The interval half-width was 1.14 points against a pre-set floor of 1.0, so the result is inconclusive at the planned precision; the sealed rule reads it as selection worse.
- Label: actual local execution; derived from the sealed analysis
- Evidence: results/extension/summary.json#/primary/ci95, results/extension/summary.json#/primary/sd_diff, PROTOCOL.md#Evaluation cohort
- Display values: 1.14, 1.0

## C3
- Text: The fixed 78 square averaged 73.67 IoU against 72.10 for selection; random pick gave 71.67 and the label-using oracle best of three gave 78.10.
- Label: actual local execution, independently validated
- Evidence: results/extension/summary.json#/mean_iou
- Display values: 78, 73.67, 72.10, 71.67, 78.10

## C4
- Text: Each square alone: 44 gave 67.27, 78 gave 73.67, 92 gave 73.36 mean IoU.
- Label: actual local execution, independently validated
- Evidence: results/extension/summary.json#/mean_iou/side44, results/extension/summary.json#/mean_iou/side78, results/extension/summary.json#/mean_iou/side92
- Display values: 44, 67.27, 78, 73.67, 92, 73.36

## C5
- Text: The two arms differed on 261 of 360 images: selection was better on 117 and the fixed square on 144.
- Label: actual local execution, independently validated
- Evidence: results/extension/summary.json#/discordant, results/extension-validation.json#/recomputed
- Display values: 261, 360, 117, 144

## C6
- Text: The selected run was also the IoU-best of the three on 148 of 360 images (0.411), and the rule picked the 44 square for 207 of 360 images.
- Label: actual local execution, independently validated
- Evidence: results/extension/summary.json#/mechanism_check_oracle_agreement, results/extension/summary.json#/picked_counts
- Display values: 148, 360, 0.411, 44, 207

## C7
- Text: With the fixed 78 square on 100 validation images, our reimplementation gave accuracy 88.80, IoU 76.56 and DICE 83.74, against 88.3, 76.8 and 84.6 reported on the 1,020 test images.
- Label: actual local execution (fidelity check, different split)
- Evidence: BASELINE_FIDELITY.md#Verdict, results/dev/dev.json, results/receipts/dev-run-2.json.gz
- Display values: 78, 100, 88.80, 76.56, 83.74, 88.3, 76.8, 84.6, 1,020

## C8
- Text: An independent validator passed 13 of 13 checks and rejected 6 of 6 planted corruptions.
- Label: independent validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 13, 6

## C9
- Text: A clean rerun of 100 of the 360 images matched every per-image value exactly and the picked square on 100 of 100.
- Label: fresh reproduced (partial, 100 of 360)
- Evidence: results/rerun.json#/matched, results/rerun.json#/max_abs_gap, results/receipts/rerun-clean.json.gz
- Display values: 100, 360

## C10
- Text: Not run: the full 1,020-image Table 1 reproduction, the clean rerun of images 101 to 360, and CUB, LSUN Car and the SegNet phase 2.
- Label: unrun
- Evidence: CONTINUATION.md, PROTOCOL.md#Unrun
- Display values: 1,020, 1, 101, 360, 2
