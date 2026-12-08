# scripts

- `run_dev.py`: development runs on the 'valid' list (baseline fidelity check).
- `run_extension.py`: the sealed extension run over the 360-image cohort. Refuses to start if the seal does not match or the output folder exists.
- `analysis.py`, `common.py`: paired statistics, bootstrap interval, verdict rule and shared helpers.
- `rerun_subset.py`: clean rerun of the first n cohort images through the sealed runner.
- `receipt.py`: runs a command and writes a gzipped receipt (command, times, exit code, output).
