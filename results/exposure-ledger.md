# Exposure ledger

Which images were looked at, and by what, before the seal.

| date | split (setid.mat key) | images | what was computed | by |
|---|---|---|---|---|
| 2026-12-05 | val ('valid'), first 100 in list order | 100 of 1,020 | IEM from squares 44, 78 and 92 (lambda 0.001) and from square 78 with lambda 0; per-image accuracy, IoU, DICE and final inpainting error | scripts/run_dev.py |
| 2026-12-05 | test ('trnid') | 0 of 1,020 | only the list length (1,020) was read; no image or mask was loaded | interactive check |

No test-split image or mask was loaded before the seal.
