# validate

- `validate_extension.py`: independent check of the extension outputs. It imports no producer module and reads `results/extension/per_image.json`, `summary.json`, `setid.mat` and `freeze.json`. It writes a record such as `results/extension-validation.json`.
- `compare_rerun.py`: compares a clean rerun folder with the first results, value by value, and writes `results/rerun.json`.
