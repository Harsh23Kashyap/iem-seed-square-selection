# Data and licenses

## Data
- Oxford 102 Category Flower Dataset, Nilsback and Zisserman, https://www.robots.ox.ac.uk/~vgg/data/flowers/102/. Files: setid.mat, 102flowers.tgz, 102segmentations.tgz (sizes and sha256 in environment/README.md). The page states no license, so the images, masks and split file are not redistributed here. The site shows derived per-image scores and the projected case data only.

## Paper
- Savarese, Kim, Maire, Shakhnarovich and McAllester, "Information-Theoretic Segmentation by Inpainting Error Maximization", CVPR 2021, arXiv 2012.07287v3. Cited, not copied.

## Code
- Our code (src, scripts, tests, validate, website): MIT license, see LICENSE.
- Authors' code, https://github.com/lolemacs/iem-code at f7b66a98: no license file, so it is not included. Our implementation was written fresh from the paper's equations.
- Python dependencies (pinned in environment/uv.lock): torch 2.5.1 (BSD-style), numpy 2.1.3 (BSD), scipy 1.14.1 (BSD), pillow 11.0.0 (MIT-CMU), pytest 8.3.3 (MIT).
- Site build dependencies: Vite and TypeScript (MIT), development only.
