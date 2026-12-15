# Challenge 1.18 submission

**Public team branch:** <https://github.com/fznumber/michack3-trustworthy-atoms/tree/feature/trustworthy-atoms>

The complete Tiksi submission package is in
[`submissions/reto-1-18/`](submissions/reto-1-18/).

Start with:

- [`submissions/reto-1-18/README.md`](submissions/reto-1-18/README.md) — method,
  results, reproduction, declarations, interpretation, and attribution.
- [`submissions/reto-1-18/document/tiksi-reto-1-18.pdf`](submissions/reto-1-18/document/tiksi-reto-1-18.pdf)
  — final two-page scientific document.
- [`submissions/reto-1-18/video/tiksi-reto-1-18.mp4`](submissions/reto-1-18/video/tiksi-reto-1-18.mp4)
  — final 110.8-second video with English voice-over; synchronized captions
  are provided as SRT. The narration is transparently labeled as Edge TTS
  synthesis in `THIRD_PARTY_NOTICES.md`.
- [`submissions/reto-1-18/experimental/predictions.csv`](submissions/reto-1-18/experimental/predictions.csv)
  — standalone scorer-compatible coordinates and confidence for all ten
  experimental images.
- [`submissions/reto-1-18/experimental/trustworthy.png`](submissions/reto-1-18/experimental/trustworthy.png)
  — original/enhanced images, references, predictions, change states, and
  reliability flags.
- [`docs/team-method.md`](docs/team-method.md) — frozen development protocol.
- [`docs/team-results.md`](docs/team-results.md) — full results, failure
  analysis, scientific interpretation, and limitations.
- [`docs/team-submission.md`](docs/team-submission.md) — source of the final
  two-page scientific document.
- [`docs/team-video-storyboard.md`](docs/team-video-storyboard.md) — shot list,
  narration, source figures, and recording checklist for the final video.

Verify the packaged artifacts with:

```bash
cd submissions/reto-1-18
sha256sum -c MANIFEST.sha256
```
