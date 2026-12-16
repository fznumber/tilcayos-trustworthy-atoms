# Can we trust the atoms?

**Microscopy Hackathon 3 · Challenge 1.18**  
**Team Tilcayos** · CPU-only · deterministic · fully open

> When an image gets cleaner, do its atomic measurements get better?

We built a system that detects projected atomic columns in raw and enhanced
STEM images, exposes every measurement change caused by enhancement, and
ranks images that are likely to produce unreliable detections.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fznumber/tilcayos-trustworthy-atoms/blob/main/notebooks/01_getting_started.ipynb)

## Final deliverables

| Deliverable | Link |
|---|---|
| Two-minute narrated video | [MP4, 1080p, 111.0 s](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.mp4) · [direct download](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.mp4) |
| Video captions | [SRT](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.srt) · [direct download](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.srt) |
| Two-page scientific document | [Open PDF](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.pdf) · [direct download](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.pdf) · [Markdown source](submissions/reto-1-18/document/tilcayos-reto-1-18.md) |
| Standalone experimental predictions | [predictions.csv](submissions/reto-1-18/experimental/predictions.csv) |
| Complete checksum-verified package | [repository folder](submissions/reto-1-18/) · [one-file ZIP](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18-submission.zip) |
| Frozen method and protocol | [docs/team-method.md](docs/team-method.md) |
| Full results and interpretation | [docs/team-results.md](docs/team-results.md) |
| Scientific write-up source | [docs/team-submission.md](docs/team-submission.md) |
| Video storyboard and narration | [docs/team-video-storyboard.md](docs/team-video-storyboard.md) |

The PDF is a complete, unencrypted, two-page A4 document. It passes
`pdfinfo`, Ghostscript and text-extraction checks. If GitHub's embedded file
viewer is blocked by a browser, use **Open PDF** or **direct download**; both
serve the same file (SHA-256
`92dbb2563f0b41097c2071f39814ad50dbdfc847b6ee23eb8d32a7ec5caeaac6`).

## Headline results

All metrics use the challenge's shared **2-pixel one-to-one matching radius**
and report **full coverage**: no image or prediction is filtered from the
headline result. An image succeeds when F1 is at least 0.8.

| Evaluation | Raw starter F1 | Gaussian starter F1 | **Tilcayos F1** | Tilcayos matched error (px) |
|---|---:|---:|---:|---:|
| Full synthetic test: 404 scenes / 4,848 images | 0.8288 | 0.9558 | **0.9742** | **0.4013** |
| Experimental transfer: 10 images | 0.9436 | 0.9274 | **0.9521** | **0.2581** |

At 50% accepted coverage on the synthetic test, the proposed failure ranker
reduces the accepted-image failure rate from **4.414%** (Gaussian starter) to
**0.124%**, while retaining **49.938% reliable yield over all images**.

![Full-coverage quality and selective reliability](submissions/reto-1-18/synthetic-test/results.png)

## Why this question matters

A detected maximum in a two-dimensional STEM projection represents an
**atomic column**, not necessarily a single atom. Enhancement can make a
lattice easier to see, but it can also move a maximum, merge neighbouring
columns, suppress a weak column, or create a maximum unsupported by the raw
data. Visual sharpness alone therefore does not establish measurement
validity.

Our central distinction is:

> **A cleaner image is not automatically a better measurement.** Raw and
> enhanced measurements must be compared explicitly, and their disagreement
> must remain visible.

## Our method

### 1. Frozen detector and enhancement

The same local-max/centroid detector is run in four configurations:

| Method | Gaussian sigma | Minimum distance | Threshold | Role |
|---|---:|---:|---:|---|
| `raw_default` | 0 | 4 px | 0.25 | Official raw starter baseline |
| `gaussian_default` | 1 | 4 px | 0.25 | Official Gaussian starter baseline |
| `raw_matched` | 0 | 3 px | 0.15 | Raw support view using proposal settings |
| **`enhanced`** | **1.5** | **3 px** | **0.15** | **Frozen Tilcayos proposal** |

The proposal was selected using **synthetic validation data only**. Its
improvement over Gaussian is a joint detector-plus-enhancement result; we do
not attribute it to smoothing alone. The controlled enhancement comparison
remains `raw_default` versus `gaussian_default`.

### 2. One-to-one raw/enhanced audit

Every proposed enhanced detection is matched one-to-one with a raw detection
within 2 pixels. Each detection receives an auditable state:

- **stable** — present in both views, displaced by at most 1 pixel;
- **moved** — present in both views, displaced by more than 1 pixel;
- **gained** — present only after enhancement;
- **lost** — present only before enhancement.

These labels are descriptive, not physical verdicts. A lost raw maximum may be
noise, and an approximate reference may omit a real column.

### 3. Two levels of reliability

- **Per column:** local prominence combined with raw/enhanced geometric
  agreement. Enhancement-only detections receive low reliability. This is a
  geometric review signal, not a probability.
- **Per image:** a 25-feature logistic model predicts whether full-image F1 is
  below 0.8. It is fitted only on 96 grouped synthetic validation scenes
  (1,152 images); all 12 noise variants of a scene remain in one fold.
  Reference coordinates are never features or inference inputs.

The frozen model is a deterministic **3,100-byte JSON** file with SHA-256:

```text
ea57fbaf53b2a394e4064ce065f30b5e40d6f565004e6fe31977f151a63cc365
```

## What changed in the experimental images?

The paired audit contains:

| Change | Count |
|---|---:|
| Stable | 725 |
| Moved by more than 1 px | 14 |
| Gained after enhancement | 0 |
| Lost after enhancement | 26 |

The proposal finds 35 of the 51 columns missed by the Gaussian starter, with
only two additional detections and slightly lower matched position error.
The median displacement among surviving detections is 0.279 px.

![Experimental raw/enhanced audit](submissions/reto-1-18/experimental/trustworthy.png)

## Failure analysis is part of the result

The lowest-F1 synthetic image, `ladder-00203-noise-11`, has F1 0.1887 and
confidence 0.00631, so the ranker correctly places it near the bottom.
`ladder-00325-noise-10` has F1 0.1892 and confidence 0.0000078.

The method is not perfect: `ladder-00010-noise-11` has F1 0.505 but confidence
0.142, so some failure modes remain only intermediate risk. The weakest
experimental image (`00007`) reaches F1 0.9067; its limitation is precision
(0.8395), not recall (0.9855).

![Lowest-F1 synthetic failure](submissions/reto-1-18/synthetic-test/worst_failure.png)

## Important limitations

- The synthetic scenes are procedural Gaussian lattices, not multislice or
  electron-dose simulations.
- A detected peak is a projected atomic column, not necessarily one atom.
- A missing detection is **not** evidence of a vacancy or atomic absence.
- Experimental annotations are approximate references.
- Pooled pixel errors are not a common physical resolution; ParticleLocSeg
  provides no verified per-image pixel calibration.
- Ten experimental images cannot establish universal transfer robustness.
- All ten experimental images pass F1 >= 0.8 and their learned confidences are
  nearly saturated, so synthetic-to-experimental calibration is **not
  demonstrated**.

We report these limits because the challenge asks whether measurements can be
trusted, not only whether a detector can score well.

## Reproduce the method

### Local installation

Python 3.10 or newer; no GPU is required.

```bash
git clone https://github.com/fznumber/tilcayos-trustworthy-atoms.git
cd tilcayos-trustworthy-atoms
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[confidence]'
```

### Download and prepare public data

```bash
python -m atoms_challenge.cli download --kind ladder --allow-large
python -m atoms_challenge.cli download
python -m atoms_challenge.cli prepare --kind ladder --allow-large \
  --source data/raw/simulated_SSIM_test_set.pkl \
  --out data/prepared/ladder-all
python -m atoms_challenge.cli prepare \
  --source data/raw/experimental_test_set.pkl \
  --out data/prepared/experimental
```

### Evaluate the frozen method

```bash
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/ladder-all --split test \
  --out outputs/trustworthy-ladder-all-test
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/experimental --split test \
  --out outputs/trustworthy-experimental
```

The command writes full-coverage metrics, per-image results, selective
coverage curves, a row-level change audit, standalone scorer-compatible
predictions, and figures. To reproduce the confidence model byte-for-byte:

```bash
PYTHONPATH=src python scripts/fit_image_confidence.py \
  --data data/prepared/ladder-all --split validation \
  --out src/atoms_challenge/models/image_confidence.json
```

### Verify the submitted package

```bash
cd submissions/reto-1-18
sha256sum -c MANIFEST.sha256
```

Run the test suite from the repository root:

```bash
PYTHONPATH=src python -m pytest -q
```

## Repository map

```text
src/atoms_challenge/
  trustworthy.py       # detector comparison, audit, reliability, figures
  cli.py               # trustworthy subcommand
  models/              # frozen 25-feature confidence model
scripts/
  fit_image_confidence.py
  render_submission_doc.py
  make_submission_video.py
docs/team-*.md         # protocol, results, write-up and storyboard
submissions/reto-1-18/ # final predictions, metrics, PDF, video and manifest
tests/                 # core and trustworthy-pipeline tests
```

## Data, models, and declaration

- **External training data:** none beyond the challenge's public ParticleLocSeg
  synthetic validation split.
- **Pretrained models:** none.
- **Trained artifact:** one 25-feature logistic model, fitted on 1,152
  synthetic validation images from 96 base scenes with grouped five-fold CV.
- **Experimental references:** evaluation-only; never used for parameter
  selection, model fitting, filtering, or inference.
- **Detection/evaluation:** shared 2-pixel one-to-one matching; full-coverage
  F1; F1 >= 0.8 image-success threshold.
- **Selective evaluation:** images are ranked by confidence, not filtered by
  the scorer. Full-coverage and accepted-subset results are both reported.
- **Determinism:** fixed detector parameters, fixed model coefficients, fixed
  CV seed 2026; no stochastic inference.

## Attribution and license

ParticleLocSeg data: Henrik Eliasson, “Model Weights and Data”, Zenodo
(2024), DOI <https://doi.org/10.5281/zenodo.10887716>, CC BY 4.0. Associated
paper: Eliasson & Erni, *npj Computational Materials* (2024), DOI
<https://doi.org/10.1038/s41524-024-01360-0>.

This standalone Team Tilcayos repository was developed from the public
challenge starter at
<https://github.com/DL4EM/michack3-trustworthy-atoms>; its history, MIT
license, and attribution are preserved. The upstream organization does not
sponsor or endorse this solution. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
and [LICENSE](LICENSE).
