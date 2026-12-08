# src

- `iem.py`: phase 1 IEM (inpainting by repeated Gaussian blur, inpainting error, mask updates on the boundary ring, square initialisation, and accuracy, IoU and DICE scoring), reimplemented from the paper's equations.
- `data.py`: loads Oxford 102 Flowers images and masks at 128 x 128 and the split ids from setid.mat.

Both files are sealed in `results/freeze.json`.
