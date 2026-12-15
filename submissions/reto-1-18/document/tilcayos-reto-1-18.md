# Can we trust the atoms?

**Microscopy Hackathon 3 — Challenge 1.18**  
**Team Tilcayos** · 15 December 2026

## Abstract

Atomic-resolution scanning transmission electron microscopy (STEM) uses detected
intensity maxima to measure projected atomic columns. Enhancement can make a
lattice easier to see, yet it can also shift a maximum, merge neighbouring
columns, suppress a weak column, or create a maximum unsupported by the raw
data. We developed a deterministic, CPU-only system that asks two questions:
does enhancement preserve atomic-column measurements, and can unreliable
measurements be identified? A local-max/centroid detector is run before and
after Gaussian enhancement. The two detection sets are matched one-to-one and
every difference is exposed as stable, moved, gained, or lost. A geometric
per-column reliability signal and a synthetic-trained image-level failure
ranker make uncertainty visible. On the complete 404-scene/4848-image
controlled synthetic test, the proposed method reaches F1 0.9742 versus 0.9558
for the Gaussian starter and 0.8288 for the raw starter, while reducing mean
matched position error from 0.4609 to 0.4013 px. On ten experimental images it
reaches F1 0.9521 versus 0.9274 for Gaussian and 0.9436 for raw. At 50%
accepted coverage, the failure ranker reduces the accepted-image failure rate
from 4.414% to 0.124%. These results support enhancement under this controlled
benchmark, but do not establish physical atomic positions or universal
experimental robustness.

## 1. Problem and scientific significance

A detected peak in a 2-D STEM projection represents an **atomic column**, not
necessarily a single atom: several atoms may contribute along the beam
direction. Column positions and spacings are used to infer lattice structure,
interfaces, defects, and—with suitable calibration—local strain. Enhancement
is attractive because low-dose or noisy images can hide weak columns.
However, visual sharpness is not a sufficient measurement criterion. A smooth
image may yield fewer columns or move a measured coordinate by enough to alter
an apparent spacing or structural irregularity. Conversely, a raw image may
look worse while retaining columns that enhancement suppresses.

This creates a scientific distinction between **appearance** and
**measurement validity**. A defensible method must report detection and
localization together, retain every evaluation image, expose measurement
changes, and avoid treating a missing detection as proof of atomic absence.
The challenge uses a shared 2-pixel matching radius and F1 >= 0.8 as its image
success threshold; we follow both.

## 2. Method

### Controlled detector comparison

We reproduce the starter's same detector on the raw image and after Gaussian
smoothing (`sigma=1 px`). This pair isolates enhancement. The starter detector
normalizes intensity, finds local maxima, suppresses neighbours, and refines
each maximum with a local centroid.

### Frozen proposed detector

A grid over Gaussian sigma, minimum peak distance, and detection threshold is
selected only on nine synthetic validation base scenes (108 correlated noise
variants). The frozen proposal uses Gaussian `sigma=1.5`, minimum distance 3
px, and threshold 0.15. The public ladder is then prepared in full: 96 scenes
(1152 images) remain validation and 404 scenes (4848 images) form test. All 12
noise variants of a scene always remain in the same split.

### Raw/enhanced change audit

For every image, proposed enhanced detections and a raw run with the same
detector settings are matched one-to-one within 2 px. A surviving pair is
**stable** when displacement is at most 1 px and **moved** otherwise. An
enhanced-only detection is **gained**; a raw-only detection is **lost**. These
labels are deliberately descriptive: a lost raw maximum may be noise, not a
real column.

### Two levels of reliability

Per-column reliability combines the starter's local-prominence signal with
raw/enhanced geometric agreement; enhancement-only detections receive a low
value. This is a geometric uncertainty signal, not a probability.

Image confidence is a 25-feature logistic model predicting whether full-image
F1 is below 0.8. Features include detector counts and agreement, displacement
statistics, noise, gradient energy, and high-frequency energy. The model is
fitted only on the 96 synthetic validation scenes. Five-fold cross-validation
keeps all variants of a scene together. It reaches average precision 0.7490,
ROC AUC 0.9919, and Brier score 0.00566. Reference coordinates are never
features or inference inputs.

## 3. Results

### Full synthetic test

| Method | F1 | Precision | Recall | Mean matched error (px) |
|---|---:|---:|---:|---:|
| Raw starter | 0.8288 | 0.7508 | 0.9250 | 0.7384 |
| Gaussian starter | 0.9558 | 0.9892 | 0.9246 | 0.4609 |
| **Proposed** | **0.9742** | **0.9919** | **0.9571** | **0.4013** |

The proposal improves pooled F1 by 0.0184 over Gaussian and reduces matched
position error by 0.0596 px. These are joint detector-plus-enhancement gains;
we do not attribute them to smoothing alone. The raw/Gaussian starter pair
remains the controlled enhancement comparison.

### Experimental transfer

| Method | F1 | Precision | Recall | Mean matched error (px) |
|---|---:|---:|---:|---:|
| Raw starter | 0.9436 | 0.9236 | 0.9644 | 0.4103 |
| Gaussian starter | 0.9274 | 0.9274 | 0.9274 | 0.2609 |
| **Proposed** | **0.9521** | **0.9283** | **0.9772** | **0.2581** |

The proposed method finds 35 of the 51 columns missed by Gaussian starter,
with two additional detections and slightly lower matched error. Its paired
audit contains 725 stable, 14 moved, zero gained, and 26 lost raw maxima. The
median displacement among surviving detections is 0.279 px.

### Reliability versus coverage

At 25%, 50%, 75%, and 100% accepted coverage, the proposed accepted-image
failure rates are 0.165%, 0.124%, 0.220%, and 1.300%. The Gaussian starter's
corresponding rates are 6.848%, 4.414%, 3.163%, and 2.599%. The proposed
reliable yield is 24.959%, 49.938%, 74.835%, and 98.700% of **all** images.
The headline remains full-coverage F1; selective results expose abstention
rather than hiding it.

### Failure analysis

The lowest-F1 synthetic image, `ladder-00203-noise-11`, has F1 0.1887 and
confidence 0.00631, so the ranker correctly places it near the bottom.
`ladder-00325-noise-10` has F1 0.1892 and confidence 0.0000078. The method is
not perfect: `ladder-00010-noise-11` has F1 0.505 but confidence 0.142, so
some failure modes remain only intermediate risk.

The weakest experimental image (`00007`) has F1 0.9067. Its limitation is
precision (0.8395), not recall (0.9855): almost every reference is found, but
extra maxima are proposed. Since experimental annotations are approximate,
an overlay is required to distinguish noise, unannotated real structure, or a
reference artifact.

## 4. Interpretation and limitations

The data demonstrate that enhancement can improve detection and localization
together, while changing the matched measurement set. Cross-processing
agreement exposes those changes: in the experimental set no enhancement-only
column is introduced, but 14 surviving columns move by more than 1 px. This is
evidence for review, not for deciding physical presence or absence.

The limits are equally important. Synthetic scenes are procedural Gaussian
lattices, not multislice or electron-dose simulations. Experimental references
are approximate. Pooled pixel errors are not a common physical resolution, and
ParticleLocSeg has no verified per-image calibration. Ten experimental images
cannot establish universal robustness. All ten pass the success threshold and
their learned confidences nearly saturate, so synthetic-to-experimental
calibration is **not demonstrated**. Finally, a missing detection is not
evidence of a vacancy or atomic absence.

## 5. Reproducibility and declaration

The code is MIT licensed; data remain CC BY 4.0 and are cited below. Runtime
is CPU-only and deterministic. The 3.1-kB confidence model is included as
JSON and can be reproduced byte-for-byte. Tests cover matching, change
classification, model contract, complete-image coverage, and scorer
compatibility. No external pretrained model or training data beyond the
public synthetic validation split is used. Experimental references are
evaluation-only.

**Data:** H. Eliasson, “Model Weights and Data”, Zenodo (2024), DOI
`10.5281/zenodo.10887716`, CC BY 4.0. **Paper:** H. Eliasson and R. Erni,
*npj Computational Materials* (2024), DOI `10.1038/s41524-024-01360-0`.
