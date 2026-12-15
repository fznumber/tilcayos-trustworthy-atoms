# Challenge 1.18 results and scientific interpretation

**Team:** Tilcayos  
**Evaluation radius:** 2 pixels  
**Image success threshold:** F1 >= 0.8  
**Data:** ParticleLocSeg public controlled noise ladder (500 base scenes) and ten ParticleLocSeg experimental images

## Headline results

### Full synthetic test split

The deterministic test split contains 404 base scenes and 4848 correlated noise
variants. Counts are pooled over every image; position error includes matched
columns only.

| Method | F1 | Precision | Recall | Mean matched error (px) | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| `raw_default` | 0.8288 | 0.7508 | 0.9250 | 0.7384 | 275,434 | 91,441 | 22,334 |
| `gaussian_default` | 0.9558 | 0.9892 | 0.9246 | 0.4609 | 275,314 | 2,995 | 22,454 |
| **`enhanced` (proposed)** | **0.9742** | **0.9919** | **0.9571** | **0.4013** | 284,999 | 2,323 | 12,769 |

The proposal improves pooled F1 by 0.0184 over the starter's Gaussian
baseline and reduces matched position error by 0.0596 px. Relative to the raw
starter, it improves F1 by 0.1454 and reduces matched error by 0.3371 px.
These are joint detector-plus-enhancement gains; the controlled enhancement
comparison remains `raw_default` versus `gaussian_default`.

### Experimental transfer

The ten experimental images are a small, approximate-reference transfer test,
not independent evidence of physical atom localization.

| Method | F1 | Precision | Recall | Mean matched error (px) | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| `raw_default` | 0.9436 | 0.9236 | 0.9644 | 0.4103 | 677 | 56 | 25 |
| `gaussian_default` | 0.9274 | 0.9274 | 0.9274 | 0.2609 | 651 | 51 | 51 |
| `raw_matched` | 0.9461 | 0.9072 | 0.9886 | 0.4174 | 694 | 71 | 8 |
| **`enhanced` (proposed)** | **0.9521** | **0.9283** | **0.9772** | **0.2581** | 686 | 53 | 16 |

The proposed method has the best experimental F1 of the four methods. It
recovers 35 of the 51 columns missed by the starter Gaussian method, at the
cost of two additional detections. Matched position error remains slightly
lower than the Gaussian baseline (0.2581 versus 0.2609 px).

## Reliability versus coverage

A failed image is one with F1 < 0.8. The scorer ranks whole images by
`image_confidence`; it does not filter individual predictions. The table
therefore reports accepted-image failure rate and reliable yield over **all**
images, as required by the shared protocol.

| Accepted coverage | Proposed failure rate | Proposed reliable yield | Gaussian baseline failure rate | Gaussian baseline reliable yield |
|---:|---:|---:|---:|---:|
| 25% | 0.165% | 24.959% | 6.848% | 23.288% |
| 50% | 0.124% | 49.938% | 4.414% | 47.793% |
| 75% | 0.220% | 74.835% | 3.163% | 72.628% |
| 100% | 1.300% | 98.700% | 2.599% | 97.401% |

At full coverage, 63 of 4848 synthetic test images fail. The frozen
confidence model places the worst failures at the bottom of the ranking. The
lowest-F1 image, `particlelocseg-ladder-00203-noise-11`, has F1 0.1887 and
confidence 0.00631; `particlelocseg-ladder-00325-noise-10` has F1 0.1892 and
confidence 0.0000078; `particlelocseg-ladder-00463-noise-11` has F1 0.2889 and
confidence 0.0000445. This is a substantial improvement over the starter's
local-prominence heuristic, which ranked several failures among the most
confident images.

The model does **not** solve every failure. Scene
`particlelocseg-ladder-00010-noise-11` has F1 0.505 but confidence 0.142, so
it remains an intermediate-risk case rather than a top-ranked rejection.

## Raw/enhanced change audit

On the experimental images, the paired raw/enhanced audit finds:

| Change | Count |
|---|---:|
| stable | 725 |
| moved (>1 px) | 14 |
| gained after enhancement | 0 |
| lost after enhancement | 26 |

The median displacement among surviving detections is 0.279 px and the mean
is 0.334 px. No enhancement-only detection was introduced in this transfer
set. The 26 lost raw maxima require caution: on unsmoothed images many maxima
are noise, so a disappeared maximum is not proof that an atom was removed.
Likewise, an approximate reference can omit a real column. These flags mark
measurements for inspection; they do not establish physical presence or
absence.

The weakest experimental image by F1 is
`particlelocseg-experimental-00007-original` (F1 0.9067). Its main limitation
is precision (0.8395), not recall (0.9855): the detector finds almost every
reference column but also proposes extra maxima. The paired audit contains 80
stable, one moved and one lost detection for this image, so the extra maxima
are often stable across raw and enhanced views. This may reflect unsupported
material, image contrast, or incompleteness of the approximate annotation;
overlays are required to distinguish those explanations.

## What the data demonstrate

1. **Enhancement can improve detection and localization simultaneously.** On
   synthetic scenes, Gaussian enhancement changes the scientific trade-off:
   it removes many noise maxima while retaining more true columns and reducing
   matched position error.
2. **A visually cleaner image is not automatically a better measurement.** The
   starter Gaussian baseline has a better matched-only position error than raw
   on experimental images but lower F1 because it loses more columns.
3. **Cross-processing agreement is useful evidence.** Stable, moved, gained and
   lost detections make enhancement-induced changes inspectable. In the
   experimental set, no enhancement-only column was introduced, while 14
   surviving columns moved by more than 1 px.
4. **A failure ranker learned on grouped synthetic validation can identify
   many noisy failures.** At 50% acceptance it reduces the accepted failure
   rate from 4.414% (Gaussian baseline) to 0.124% while preserving 49.938%
   reliable yield over all images.

## What the data do not establish

- The synthetic scenes are procedural Gaussian lattices, not multislice or
  electron-dose simulations. They do not model shot noise, detector MTF,
  specimen thickness, drift, radiation damage, or all real STEM contrast
  mechanisms.
- Experimental annotations are approximate. Agreement with them measures
  consistency with those references, not exact physical atomic positions.
- Pixel errors pooled across images are not a common physical resolution.
  ParticleLocSeg provides no verified per-image pixel calibration.
- Ten experimental images cannot establish universal transfer robustness.
- The learned confidence is trained on synthetic validation data. It separates
  synthetic failures well, but all ten experimental images pass the F1 >= 0.8
  criterion and their confidence scores are nearly saturated. There is
  therefore no experimental failure set with which to validate calibration.
- A missing detection is not evidence of a vacancy or atomic absence.

## Reproduction

```bash
python -m pip install -e '.[confidence]'
python -m atoms_challenge.cli download --kind ladder --allow-large
python -m atoms_challenge.cli prepare --kind ladder --allow-large \
  --source data/raw/simulated_SSIM_test_set.pkl \
  --out data/prepared/ladder-all
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/ladder-all --split test \
  --out outputs/trustworthy-ladder-all-test
python -m atoms_challenge.cli trustworthy \
  --data data/prepared/experimental --split test \
  --out outputs/trustworthy-experimental
```

The submission candidate is the standalone
`outputs/trustworthy-experimental/predictions_enhanced.csv`. The supporting
figures are `outputs/trustworthy-experimental/trustworthy.png`,
`outputs/trustworthy-ladder-all-test/worst_failure.png`, and
`outputs/trustworthy-ladder-all-test/results.png`. The final checksum-verified
bundle is in `submissions/reto-1-18/`; it also contains the two-page document,
narrated video, SRT captions, and the frozen model.
