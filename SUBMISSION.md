# Challenge 1.18 submission

**Public team repository:** <https://github.com/fznumber/tilcayos-trustworthy-atoms>

The complete Tilcayos submission package is in
[`submissions/reto-1-18/`](submissions/reto-1-18/) and can also be downloaded
as [one ZIP file](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18-submission.zip).

Direct deliverable links (these avoid GitHub's embedded file viewer):

- [Open the two-page PDF](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.pdf)
  · [download the PDF](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.pdf)
- [Watch the final video](https://fznumber.github.io/rl-stem-web/docs/assets/reto-1-18/tilcayos-reto-1-18.mp4)
  · [download the video](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.mp4)
- [Download the captions](https://github.com/fznumber/tilcayos-trustworthy-atoms/releases/download/v1.0-submission/tilcayos-reto-1-18.srt)

The PDF is a complete, unencrypted, two-page A4 document. It passes
`pdfinfo`, Ghostscript and text-extraction checks; its SHA-256 is
`92dbb2563f0b41097c2071f39814ad50dbdfc847b6ee23eb8d32a7ec5caeaac6`.

Start with:

- [`submissions/reto-1-18/README.md`](submissions/reto-1-18/README.md) — method,
  results, reproduction, declarations, interpretation, and attribution.
- [`submissions/reto-1-18/document/tilcayos-reto-1-18.pdf`](submissions/reto-1-18/document/tilcayos-reto-1-18.pdf)
  — final two-page scientific document (the direct download and browser links
  are listed above).
- [`submissions/reto-1-18/video/tilcayos-reto-1-18.mp4`](submissions/reto-1-18/video/tilcayos-reto-1-18.mp4)
  — final 111.0-second video with English voice-over; synchronized captions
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
