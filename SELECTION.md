# Paper selection: Michael Maire, University of Chicago

Quick depth (speed first): two candidates, checked in order, first that passes the feasibility gate wins. Checked 2026-12-05.

## Candidate 1: Hierarchical Implicit Neural Emulators

- Venue and year: arXiv preprint 2506.04528, 2025.
- Authors: Ruoxi Jiang, Xiao Zhang, Karan Jakhar, Peter Y. Lu, Pedram Hassanzadeh, Michael Maire, Rebecca Willett. Maire is the sixth of seven authors (arXiv metadata). Affiliations not checked.
- Open access: https://arxiv.org/abs/2506.04528
- Code and license: not checked; the compute gate failed first.
- Data: turbulent fluid dynamics simulations, per the abstract. License not checked.
- Feasibility gate: authorship pass; access pass; artifact not checked; data not checked; compute fit fail; scale fail. The primary result trains neural PDE emulators on turbulent flow and evaluates long rollouts. My estimate from the abstract alone: the result cannot be reproduced on a CPU in about 15 minutes per run. That estimate is unrun and unmeasured.
- Substance scores: not scored, because the gate failed.

## Candidate 2: Information-Theoretic Segmentation by Inpainting Error Maximization (IEM)

- Venue and year: CVPR 2021. arXiv 2012.07287v3.
- Authors: Pedro Savarese (TTI-Chicago), Sunnie S. Y. Kim (Princeton University), Michael Maire (University of Chicago), Greg Shakhnarovich (TTI-Chicago), David McAllester (TTI-Chicago). Maire is the third of five authors, with a University of Chicago affiliation on the paper's first page. The paper is also on his personal publication list.
- Open access: https://arxiv.org/abs/2012.07287 and https://openaccess.thecvf.com/content/CVPR2021/html/Savarese_Information-Theoretic_Segmentation_by_Inpainting_Error_Maximization_CVPR_2021_paper.html
- Code: https://github.com/lolemacs/iem-code, commit f7b66a9855276b37aa9873fcfbafbc546e93ca72. The repository has no LICENSE file (checked with a shallow clone; files are README.md, main.py, datasets.py, models.py, metrics.py, 221 lines of Python). The code stays in private/ and the mechanism gets reimplemented for public files. The paper points to https://github.com/lolemacs/iem, which is only the project page and links to iem-code.
- Data: Oxford 102 Category Flower Dataset (Nilsback and Zisserman), https://www.robots.ox.ac.uk/~vgg/data/flowers/102/ (102flowers.tgz, 102segmentations.tgz, setid.mat). Public download. The dataset page states no license, so the data is not redistributed and goes in the shared cache only.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass with a caveat (pip-installable PyTorch code with no compile step, but no license, so it is reimplemented)
  - data: pass with a caveat (public, no stated license, not redistributed)
  - compute fit: pass
  - scale: pass
- Compute reasoning: IEM involves no training. It runs 150 greedy mask-update iterations per image with a fixed Gaussian-filter inpainter on 128 x 128 images. The paper reports under 2 minutes for about 1,000 images on one Nvidia 1080 Ti, and the README reports about 77 s for the 1,020 Flowers test images. My conservative CPU estimate is under 15 minutes per full run, which leaves room for the clean rerun inside 30 minutes. This estimate is unrun.
- Primary result to reproduce: Table 1, IEM on the 1,020 Flowers test images: accuracy 88.3, IoU 76.8, DICE 84.6. The README of the code reports IoU 76.9 with its single default initialization.
- Substance scores:
  - scientific value: 22 of 30
  - centrality: 20 of 25 (perceptual grouping and segmentation are his core area)
  - headroom: 15 of 20 (initialization, inpainter choice and the regularizer weight are open)
  - scale invariance: 13 of 15 (the method works per image, so a smaller subset keeps the mechanism)
  - application and fit: 8 of 10
  - total: 78 of 100

## Chosen paper

Chosen paper: Information-Theoretic Segmentation by Inpainting Error Maximization (CVPR 2021). It is the first of the two candidates to pass the gate. It is learning-free, runs on a CPU with PyTorch from pip, uses public data, and its primary result fits the 30-minute budget.
