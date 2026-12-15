# Team method for challenge 1.18 — frozen protocol

**Freeze date:** 15 December 2026  
**Team:** Tilcayos  
**Question:** does enhancement preserve atomic-column measurements, and can unreliable measurements be identified?

## Method

The implementation is exposed as:

```bash
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/ladder-all \
  --split test \
  --out outputs/trustworthy-ladder-all-test
```

It runs four methods on every image:

| Method | Gaussian sigma | Minimum distance | Threshold | Purpose |
|---|---:|---:|---:|---|
| `raw_default` | 0 | 4 px | 0.25 | Starter raw baseline |
| `gaussian_default` | 1 | 4 px | 0.25 | Starter enhancement baseline |
| `raw_matched` | 0 | 3 px | 0.15 | Same detector settings as the proposal, before enhancement |
| `enhanced` | **1.5** | **3 px** | **0.15** | **Frozen proposed method** |

The proposed enhanced coordinates are compared one-to-one with `raw_matched`
within 2 pixels. Every change is assigned one of four auditable states:

- **stable:** detected in both views and displaced by at most 1 pixel;
- **moved:** detected in both views but displaced by more than 1 pixel;
- **gained:** present only after enhancement;
- **lost:** present only before enhancement.

Per-column reliability combines the starter's local-prominence signal with raw/
enhanced geometric agreement. Enhancement-only detections receive a low
reliability value. This is an **uncertainty signal, not a probability**.

Image reliability is a separate synthetic-trained logistic score. It predicts
whether full-image F1 is below 0.8 from image-only and detector-consistency
features. Larger confidence means lower predicted failure risk. The fitted
JSON model is included at
`src/atoms_challenge/models/image_confidence.json`; runtime inference needs
only NumPy/SciPy.

The command writes a multi-method `predictions.csv`, a standalone
`predictions_enhanced.csv` for submission, a row-level `changes.csv`,
`summary.json`, `per_image.csv`, `selective.csv`, and three figures:
`trustworthy.png` (original/enhanced images, approximate references,
predictions, change states, and flagged unreliable regions), `worst_failure.png`
(lowest-F1 image), and `results.png` (full-coverage quality, selective failure
rate, and localization error).

## Development data and parameter freeze

### Detector and enhancement parameters

Detector parameters were selected using only the first 30 scenes of the public
controlled noise ladder. The challenge's deterministic split assigned nine
base scenes (108 correlated noise variants) to validation and 21 base scenes
(252 variants) to test. All variants of a scene remained in one split.

The grid searched Gaussian sigma in `{0, 0.5, 0.75, 1, 1.25, 1.5}`, minimum
distance in `{3, 4, 5}` pixels, and threshold in
`{0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40}`. Selection used pooled validation
F1 at the shared 2-pixel matching radius. The selected values were frozen
before running the proposed method on the synthetic test or experimental data.

### Image-confidence model

After the detector freeze, all 500 public ladder scenes were prepared. The
deterministic split contained 96 validation base scenes (1152 images) and 404
test base scenes (4848 images). The confidence model was fitted only on the 96
validation scenes. Its five-fold cross-validation kept all 12 noise variants
of a scene in the same fold. The final model was then frozen before the
4848-image test evaluation.

The model is an L2-regularized logistic regression (`C=0.3`) over 25
image-only/detector-consistency features. The reproducible fitting command is:

```bash
python -m pip install -e '.[confidence]'
PYTHONPATH=src python scripts/fit_image_confidence.py \
  --data data/prepared/ladder-all --split validation \
  --out src/atoms_challenge/models/image_confidence.json
```

Grouped cross-validation on validation gave average precision 0.7490, ROC AUC
0.9919, and Brier score 0.00566. There were 14 failed validation images
(F1 < 0.8) among 1152 images.

### Initial validation results (development only)

These numbers use the initial nine-scene/108-image validation subset used for
the detector grid.

| Method | F1 | Precision | Recall | Mean matched error (px) |
|---|---:|---:|---:|---:|
| `raw_default` | 0.8075 | 0.7090 | 0.9376 | 0.7532 |
| `gaussian_default` | 0.9797 | 0.9892 | 0.9703 | 0.4727 |
| `raw_matched` | 0.5063 | 0.3432 | 0.9648 | 0.7554 |
| **`enhanced` (proposed)** | **0.9901** | **0.9956** | **0.9847** | **0.4026** |

The low-scoring `raw_matched` result is intentional and scientifically useful:
a low threshold and tighter peak spacing create many noise maxima on unsmoothed
images, whereas Gaussian enhancement suppresses those maxima. It is therefore
used as a before-enhancement support view, not as the headline raw baseline.
The official `raw_default` remains the controlled starter comparison.

The proposed configuration improved pooled validation F1 over the starter's
Gaussian baseline by 0.0104 and reduced matched position error by 0.0702 px.
This improvement is a joint detector-plus-enhancement result; it is **not**
attributed to smoothing alone. The `raw_default` versus `gaussian_default`
pair remains the controlled comparison of enhancement alone.

## Data and model declaration

- No external training data or pretrained model is used.
- The method is deterministic and CPU-only.
- Detector parameters use only synthetic validation data.
- The confidence model uses only the public synthetic validation split and
  contains no reference coordinates at inference.
- The ten ParticleLocSeg experimental images and the synthetic test split were
  not used to select parameters or fit the confidence model.
- Experimental annotations are approximate references and are evaluation-only.
- The synthetic data are procedural Gaussian scenes, not physical
  electron-dose simulations; success does not establish physical atom
  positions.

## Final evaluation commands

After the freeze:

```bash
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/ladder-all --split test \
  --out outputs/trustworthy-ladder-all-test
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/experimental --split test \
  --out outputs/trustworthy-experimental
```

The submission candidate is the standalone
`outputs/trustworthy-experimental/predictions_enhanced.csv`. The frozen,
checksum-verified delivery bundle is `submissions/reto-1-18/`, including the
two-page document, narrated video, captions, metrics, figures, and model.
