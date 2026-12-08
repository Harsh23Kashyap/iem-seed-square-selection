# Protocol: does label-free selection among initial squares improve IEM on Flowers?

## Status at registration
UNRUN; locally frozen. Registered 2026-12-05 after the development run on 100 validation images and before any test-split image was loaded (see results/exposure-ledger.md). The seal is results/freeze.json.

## Question
Section 3.2 of the IEM paper runs three centred square initializations (sides 44, 78, 92) and keeps the mask with the highest inpainting error. Does that label-free choice give higher per-image IoU on Flowers than the single 78 square the released code uses?

## Hypothesis
Selecting, per image, the run with the highest final unregularized inpainting error gives a higher mean IoU than the fixed 78 square. Mechanism: if the IEM objective tracks segmentation quality across runs on the same image, the selected run should be the IoU-best of the three more often than chance.

Development observation, recorded before the seal so it cannot be read as a prediction: on 100 validation images the selected run averaged 75.34 IoU against 76.56 for the fixed square (paired difference minus 1.21, 95% bootstrap interval minus 3.06 to 0.63), and the 44 square was picked for 60 of 100 images. The hypothesis is kept as written in IDEAS.md before that run.

## Data
Oxford 102 Flowers, files and sha256 values in FEASIBILITY.md. Images and masks are resized (nearest, shorter side 128) and centre cropped to 128 x 128. Ground-truth foreground is every mask pixel that is not background colour, with the ReDO rule (R = 0 or G = 0 or B = 254 counts as background).

## Evaluation cohort
- Rule fixed now: the first 360 ids of the 'trnid' list in setid.mat (the 1,020-image test split under the ReDO convention), in list order. Set in scripts/run_extension.py as COHORT_N = 360.
- Size: the development slice gave a standard deviation of the paired IoU difference of 9.62 points. The precision floor is a 95% interval half-width of at most 1.0 IoU point, which needs n = ceil((1.96 x 9.62 / 1.0) squared) = 356 images. 360 is the smallest round count above that.
- The development slice was the first 100 ids of the 'valid' list; it shares no image with the cohort.

## Methods
- Treatment: run IEM from each of the three squares (44, 78, 92) with the paper's defaults (150 iterations, sigma 5, 11-tap kernel applied twice, lambda 0.001, boundary-only updates, 3 x 3 smoothing). For each image keep the run with the highest final unregularized inpainting error (src/iem.py, inpainting_error). No labels are used in the choice.
- Code: src/iem.py and src/data.py (fresh reimplementation), scripts/run_extension.py, scripts/analysis.py, scripts/common.py. Batches of 100 images.

## Control
The fixed 78 square, run in the same process on the same images (the released code's setting). Secondary controls with equal compute: one of the three runs picked uniformly at random per image (seed 20261205), and the oracle best of three, which uses labels and bounds what any selection rule can reach.

## Primary endpoint
Mean over the 360 images of the paired difference IoU(selected) minus IoU(fixed 78), IoU being the per-image max over the mask and its complement as in the released metric. Numerical target for "selection better": the 95% interval lies above 0.

## Analysis plan
- Independent unit: the image. There is no clustering (one mask per image, no repeated subjects).
- Interval: percentile bootstrap of the mean paired difference, 10,000 resamples, seed 20261205 (scripts/analysis.py).
- Minimum detectable effect: with n = 360 and SD 9.62 points the half-width is about 0.99 points, so a true mean difference of about 1.0 point or more in either direction is resolved.
- Discordant pairs: at least 50 images where the two IoUs differ are required; the development slice had 67 of 100. Below 50 the result is reported as inconclusive.
- Equivalence margin for a tie: plus or minus 2.0 IoU points. Verdicts: "selection better" if the interval is above 0; "selection worse" if below 0; "tie within margin" if inside plus or minus 2.0 and crossing 0; "inconclusive" otherwise.
- Mechanism check: oracle agreement, the fraction of images where the selected run is also the IoU-best of the three. Agreement above one third with "selection worse" means the error signal carries some information but is biased toward one square; the picked-square counts are reported to show that.
- Seeds: IEM is deterministic given the data; only the random-pick control and the bootstrap use the seed.

## Secondary measures
Mean IoU for each square alone, for random pick and for the oracle; picked-square counts; mean accuracy and DICE per arm; runtime from progress.jsonl.

## Costs
On the development slice three squares took 386.9 s for 100 images on a heavily shared CPU. The cohort of 360 images is expected to take about 23 minutes at that rate; this is an estimate, not a measurement. Run through prt heavy.

## Rerun tolerance
A clean rerun in a fresh environment must reproduce every per-image IoU and error to within 1e-4 and the same picked square for every image; the primary mean difference must match to within 1e-4. Timings are excluded.

## Failure handling
- The runner refuses to start if any sealed file changed and refuses to write into an existing output folder.
- A crashed or stopped run keeps its folder and receipt; a rerun goes to a new folder, with an AMENDMENT-n.md if anything in the sealed files has to change.
- If a cohort image fails to load, the run stops; no image is dropped silently.

## Validation scope
A separate validator, written by a different agent, recomputes IoU from saved masks or per-image records and the primary endpoint from results/extension/per_image.json without importing the producer modules. Only phase 1 IEM on Flowers is covered; CUB, LSUN Car and the SegNet phase 2 are out of scope.

## Unrun
- The extension itself, from the package folder: `environment/.venv/bin/python scripts/receipt.py results/receipts/extension-run.json.gz -- environment/.venv/bin/python scripts/run_extension.py results/extension`, launched through `python3 -m prt heavy --` from the toolkit folder with absolute paths.
- The full 1,020-image Table 1 reproduction and the clean rerun.
