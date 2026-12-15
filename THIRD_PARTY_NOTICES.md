# Third-party notices

This repository's original challenge code and team method are MIT licensed;
see `LICENSE`.

This standalone Team Tilcayos repository was developed from the public challenge
starter at <https://github.com/DL4EM/michack3-trustworthy-atoms>. Its Git
history and MIT license are preserved. The upstream organization does not
sponsor or endorse the Tilcayos method or submission.

## Public datasets

### ParticleLocSeg

Henrik Eliasson, “Model Weights and Data”, Zenodo (2024).  
Dataset DOI: <https://doi.org/10.5281/zenodo.10887716>  
License: Creative Commons Attribution 4.0 International (CC BY 4.0)  
Source record: <https://zenodo.org/records/10887716>

Associated publication: H. Eliasson and R. Erni, “Localization and
segmentation of atomic columns in supported nanoparticles for fast scanning
transmission electron microscopy”, *npj Computational Materials* (2024), DOI:
<https://doi.org/10.1038/s41524-024-01360-0>.

The public source files are not redistributed in this repository. The prepared
images, generated predictions, fitted confidence model, and result tables in
the challenge-1.18 submission package are derived from this CC BY 4.0 dataset
and retain that attribution. Source checksums and preparation decisions are
recorded in `data/sources.json` and `data/README.md`.

### Wei benchmark (optional, not used for the reported main result)

Jingrui Wei, Ben Blaiszik, Dane Morgan and Paul Voyles, “Benchmark Dataset for
Locating Atoms in STEM images”, Materials Data Facility.  
Dataset DOI: <https://doi.org/10.18126/E73H-3W6N>  
License: CC BY 4.0

The team did not use Wei data for the reported challenge-1.18 method or
results. The starter's importer and integrity notice remain available for
optional transfer evaluation.

## Python dependencies

Runtime inference uses NumPy, SciPy, and Matplotlib. Refitting the optional
image-confidence model uses scikit-learn. Pandas is required only to prepare
the large ParticleLocSeg noise ladder; h5py is required only for the optional
Wei importer. These packages are not vendored in this repository and retain
their respective upstream licenses:

- NumPy — BSD-3-Clause
- SciPy — BSD-3-Clause
- Matplotlib — Matplotlib License (BSD-compatible)
- pandas — BSD-3-Clause
- scikit-learn — BSD-3-Clause
- h5py — BSD-3-Clause

### Delivery-only tooling

Rendering the two-page document uses Python-Markdown (BSD-3-Clause) and a local
Chrome/Chromium installation. Rendering the narrated video additionally uses
Pillow (MIT-CMU) and edge-tts (LGPL-3.0-only AND MIT). The packaged narration
was synthesized with the Microsoft Edge TTS service using the
`en-US-JennyNeural` voice. The service was used only to generate the included
voice-over; the exact narration and captions are archived in the submission
package. No generated audio or text is represented as human-recorded material.
