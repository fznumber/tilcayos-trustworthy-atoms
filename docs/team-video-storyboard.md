# Two-minute video storyboard — challenge 1.18

**Title:** *Can we trust the atoms?*  
**Team:** Tilcayos  
**Format:** 16:9, 1080p, English voice-over with Spanish subtitles optional.  
**Rule:** show real generated outputs for at least 70% of the runtime; no
decorative “AI” imagery.

**Production status (15 December 2026):** rendered as
`submissions/reto-1-18/video/tilcayos-reto-1-18.mp4` (111.0 s, 1920x1080, H.264,
AAC), with synchronized captions in `tilcayos-reto-1-18.srt` and the exact
narration in `voiceover.txt`. The renderer is
`scripts/make_submission_video.py`; all numbers and figures are taken from the
frozen submission bundle. The narration is AI-synthesized with Microsoft Edge
TTS (`en-US-JennyNeural`, `+8%` rate); the exact wording is preserved in the
caption and text files for transparent review.

## Shot list

Timings correspond to the final SRT. The voice-over column is an editorial
summary; the exact spoken wording is in `submissions/reto-1-18/video/voiceover.txt`.

| Time | Visual / source | On-screen text | Voice-over |
|---|---|---|---|
| 0:00–0:15 | Split view from `experimental/trustworthy.png`: raw image with blue maxima versus enhanced image with magenta maxima. Slowly zoom into one bright column. | **A cleaner image is not automatically a better measurement.** | “Atomic-resolution images tell us where projected atomic columns are. But when we denoise an image, we may shift a peak, merge two columns, suppress a weak one—or create one the raw data do not support. Can we trust the result?” |
| 0:14.9–0:25.9 | Animated pipeline: raw + enhanced → one-to-one matching → `stable / moved / gained / lost`. | **Same detector. Every change visible.** | “Our system runs the same local-max detector before and after enhancement, matches every pair one-to-one, and exposes four outcomes: stable, moved, gained, or lost.” |
| 0:25.9–0:37.5 | Validation split diagram: 96 validation scenes / 404 test scenes; 12 noise variants grouped together. Small lock icon over experimental references. | **Frozen on synthetic validation only** | “Detector parameters are selected only on synthetic validation scenes. All noise variants stay together. Experimental references are never used for tuning or inference.” |
| 0:37.5–0:50.0 | Zoom into change panel of `experimental/trustworthy.png`: green stable, amber moved, cyan lost; then reliability heatmap with red flag. | **Coordinate-level reliability** | “Each column gets a geometric reliability signal from prominence and raw–enhanced agreement. Enhancement-only detections receive low reliability. These are review flags, not probabilities.” |
| 0:50.0–1:11.0 | `synthetic-test/results.png`: pan from F1 bars to selective-failure curve. Highlight proposed 0.9742 versus Gaussian 0.9558; highlight 0.124% at 50% coverage. | **Full coverage: F1 0.9742** · **50% coverage: 0.124% failures** | “On 4,848 synthetic test images, the proposed method reaches F1 0.9742, versus 0.9558 for Gaussian. It also reduces matched position error from 0.461 to 0.401 pixels. At half coverage, only 0.124% of accepted images fail.” |
| 1:11.0–1:19.5 | Experimental results table or bars: raw 0.9436, Gaussian 0.9274, proposed 0.9521. | **Experimental transfer: F1 0.9521** | “On ten experimental images, the method also transfers: F1 0.9521, better than both starter baselines.” |
| 1:19.5–1:30.6 | `synthetic-test/worst_failure.png`; point to missed white reference circles and noisy raw maxima. | **Failure case: F1 0.1887** | “Not every failure is solved. This extreme-noise scene has F1 0.189. The image is correctly ranked as high risk—but a missing column is still not proof that an atom is absent.” |
| 1:30.6–1:43.9 | Experimental audit figure; zoom to a moved amber column and cyan lost raw maximum. | **725 stable · 14 moved · 0 gained · 26 lost** | “On experimental data, 725 detections are stable, 14 move by more than one pixel, none are gained, and 26 raw maxima are lost. The disagreement is visible instead of hidden.” |
| 1:43.9–1:50.8 | Black screen → GitHub/repository URL, model hash, tests badge, **Tilcayos**. | **Open source · CPU-only · deterministic** | “Everything is reproducible, open, and honest about what the data do not prove. Tilcayos.” |

## Existing assets

- Main audit figure:
  `submissions/reto-1-18/experimental/trustworthy.png`
- Experimental lowest-F1 figure:
  `submissions/reto-1-18/experimental/worst_failure.png`
- Synthetic metrics and reliability curve:
  `submissions/reto-1-18/synthetic-test/results.png`
- Synthetic failure figure:
  `submissions/reto-1-18/synthetic-test/worst_failure.png`
- Standalone experimental predictions:
  `submissions/reto-1-18/experimental/predictions.csv`

## Recording checklist

- [x] Use the frozen packaged assets; do not rerun with different parameters.
- [x] Keep every quantitative number identical to the packaged `summary.json`.
- [x] Add captions for all spoken numbers.
- [x] End with the repository URL and “Tilcayos”.
- [x] Check that no experimental reference is described as ground truth.
- [x] Check that “confidence” is described as a risk ranking, not an atomic probability.
- [x] Export 1080p H.264 MP4, AAC audio, under 120 seconds.
