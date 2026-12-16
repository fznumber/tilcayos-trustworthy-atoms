# Tilcayos submission — Microscopy Hackathon 3, challenge 1.18

**Can we trust the atoms?**  
**Team repository:** <https://github.com/fznumber/tilcayos-trustworthy-atoms>

This package contains the frozen method, full-coverage
predictions and metrics for the ten ParticleLocSeg experimental images, the
404-scene synthetic test evaluation, the raw/enhanced change audit, and the
scientific interpretation. It also includes the final two-page scientific
document, the 111.0-second video with voice-over and captions, and the frozen
model needed to reproduce the reported results.

## Direct downloads

- [Open the two-page PDF](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.pdf)
  · [download the PDF](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.pdf)
- [Watch the final video](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.mp4)
  · [download the video](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.mp4)
- [Download the captions](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.srt)
- [Download this complete package as one ZIP](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18-submission.zip)

The PDF is a complete, unencrypted, two-page A4 document. It passes
`pdfinfo`, Ghostscript and text-extraction checks; its SHA-256 is
`92dbb2563f0b41097c2071f39814ad50dbdfc847b6ee23eb8d32a7ec5caeaac6`.
The PDF, Markdown and HTML sources are included below, so the document never
depends on a single viewer.

## Method in one paragraph

A local-max/centroid detector is run before and after Gaussian enhancement.
The proposed enhanced configuration (`sigma=1.5`, minimum distance 3 px,
threshold 0.15) is selected only on synthetic validation data. Raw and enhanced
detections are matched one-to-one within 2 px and classified as **stable**,
**moved**, **gained**, or **lost**. Per-column reliability combines local
prominence with raw/enhanced geometric agreement. A small logistic model,
trained only on 96 grouped synthetic validation scenes, ranks images by
predicted F1-failure risk. It never reads reference coordinates at inference.

## Final results

| Evaluation | Raw starter F1 | Gaussian starter F1 | Proposed F1 | Proposed matched error (px) |
|---|---:|---:|---:|---:|
| Full synthetic test: 404 scenes / 4848 images | 0.8288 | 0.9558 | **0.9742** | **0.4013** |
| Experimental transfer: 10 images | 0.9436 | 0.9274 | **0.9521** | **0.2581** |

At 50% accepted coverage on the synthetic test, the proposed failure ranker
reduces the accepted-image failure rate from 4.414% (Gaussian starter) to
0.124%, with 49.938% reliable yield over all images.

## Package contents

```text
document/
  tilcayos-reto-1-18.pdf   # final two-page scientific document
  tilcayos-reto-1-18.html  # rendered source for the PDF
  tilcayos-reto-1-18.md    # Markdown source of the scientific document
video/
  tilcayos-reto-1-18.mp4   # 111.0 s, 1920x1080, English voice-over
  tilcayos-reto-1-18.srt   # synchronized English captions
  voiceover.txt         # shot-by-shot narration text
experimental/
  predictions.csv       # standalone submission CSV: image_id,x,y,confidence,image_confidence
  per_image.csv         # full coverage, all 10 images and all compared methods
  selective.csv         # coverage/failure/reliable-yield curves
  summary.json          # aggregate metrics and model provenance
  changes.csv           # row-level stable/moved/gained/lost audit
  trustworthy.png       # original/enhanced/reference/change/reliability figure
  worst_failure.png     # lowest-F1 experimental image
  results.png           # F1, selective failure rate, and localization error
synthetic-test/
  per_image.csv         # all 4848 images and all compared methods
  selective.csv
  summary.json
  trustworthy.png       # change-rich synthetic example
  worst_failure.png     # lowest-F1 synthetic example
  results.png           # full synthetic metrics and reliability curve
model/
  image_confidence.json # frozen 25-feature logistic model
environment.txt
MANIFEST.sha256
```

The standalone `experimental/predictions.csv` contains one row per detected
column and includes all ten images. It can be rescored directly:

```bash
python -m atoms_challenge.cli evaluate \
  --data data/prepared/experimental \
  --predictions submissions/reto-1-18/experimental/predictions.csv \
  --out outputs/rescored
```

## Reproduction

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[confidence]'

python -m atoms_challenge.cli download --kind ladder --allow-large
python -m atoms_challenge.cli download
python -m atoms_challenge.cli prepare --kind ladder --allow-large \
  --source data/raw/simulated_SSIM_test_set.pkl \
  --out data/prepared/ladder-all
python -m atoms_challenge.cli prepare \
  --source data/raw/experimental_test_set.pkl \
  --out data/prepared/experimental

# Optional: reproduce the frozen 3,100-byte model byte-for-byte.
PYTHONPATH=src python scripts/fit_image_confidence.py \
  --data data/prepared/ladder-all --split validation \
  --out src/atoms_challenge/models/image_confidence.json

python -m atoms_challenge.cli trustworthy \
  --data data/prepared/ladder-all --split test \
  --out outputs/trustworthy-ladder-all-test
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/experimental --split test \
  --out outputs/trustworthy-experimental
```

The confidence model is included in the source tree at
`src/atoms_challenge/models/image_confidence.json` and is used by default. Its
SHA-256 is
`ea57fbaf53b2a394e4064ce065f30b5e40d6f565004e6fe31977f151a63cc365`.

The packaged document and video are also reproducible from the frozen assets.
Rendering the PDF needs Chrome/Chromium and the `document` extra; rendering
the narrated video additionally needs ffmpeg and the `video` extra. Edge TTS
requires network access only while synthesizing the voice-over.

```bash
python -m pip install -e '.[document,video]'
python scripts/render_submission_doc.py
python scripts/make_submission_video.py
```

The source narratives are [`docs/team-submission.md`](../../docs/team-submission.md)
and [`docs/team-video-storyboard.md`](../../docs/team-video-storyboard.md).
The final PDF is exactly two A4 pages, and the final MP4 is 111.0 seconds
long. The narration is generated with Microsoft Edge TTS using
`en-US-JennyNeural` at `+8%` rate; the exact text and final captions are
included for review.

## Data, models, and protocol declaration

- **External training data:** none beyond the challenge's public ParticleLocSeg
  synthetic validation split.
- **Pretrained models:** none.
- **Trained artifact:** one 25-feature logistic model (3,100-byte JSON), fitted
  on 1152 synthetic validation images from 96 base scenes. Five-fold CV kept
  every scene's 12 variants together.
- **Experimental references:** used only for evaluation, never for parameter
  selection, model fitting, filtering, or inference.
- **Detection/evaluation:** shared 2-pixel one-to-one matching radius;
  full-coverage F1; F1 >= 0.8 image-success threshold.
- **Selective evaluation:** images are ranked by confidence, not filtered by
  the scorer. Full-coverage and accepted-subset results are both reported.
- **Determinism:** fixed detector parameters, fixed model coefficients, fixed
  CV seed 2026; no stochastic inference.

## Scientific interpretation and limits

Gaussian enhancement can improve both detection and localization on procedural
synthetic scenes, but enhancement can also suppress weak maxima and shift a
surviving coordinate. The paired audit makes those effects visible instead of
equating sharpness with reliability. On the experimental transfer set, 725
detections are stable, 14 move by more than 1 px, none are gained, and 26 raw
maxima are lost; a lost raw maximum is not proof that an atom disappeared.

The synthetic test contains 63 failed images at full coverage. The learned
ranker puts the worst failures near the bottom, but it does not separate every
failure. All ten experimental images pass F1 >= 0.8 and their learned
confidences are nearly saturated, so synthetic-to-experimental calibration is
**not demonstrated**. The synthetic scenes are procedural Gaussian lattices,
not multislice/electron-dose simulations; experimental annotations are
approximate; and a missing detection does not establish a vacancy or physical
atomic absence.

Full discussion: [`docs/team-method.md`](../../docs/team-method.md),
[`docs/team-results.md`](../../docs/team-results.md), and
[`docs/team-submission.md`](../../docs/team-submission.md). Delivery narrative:
[`docs/team-video-storyboard.md`](../../docs/team-video-storyboard.md).

## Attribution

ParticleLocSeg data: Henrik Eliasson, Zenodo (2024), DOI
<https://doi.org/10.5281/zenodo.10887716>, CC BY 4.0. Associated paper:
Eliasson & Erni, *npj Computational Materials* (2024), DOI
<https://doi.org/10.1038/s41524-024-01360-0>.

The original challenge code is MIT licensed; see the repository `LICENSE` and
`THIRD_PARTY_NOTICES.md`.
