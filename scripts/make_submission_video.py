#!/usr/bin/env python3
"""Render the deterministic two-minute challenge-1.18 video package.

Requires ffmpeg/ffprobe plus ``edge-tts`` and Pillow. The script creates one
voice-over segment per shot, renders a 1920x1080 slide, concatenates the
segments, and writes an SRT caption track. Network access is needed only for
the Edge TTS synthesis; the visual and numerical content is fixed.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submissions" / "reto-1-18"
WIDTH, HEIGHT = 1920, 1080
BG = "#07111f"
FG = "#f8fafc"
MUTED = "#a8b7c9"
TEAL = "#2dd4bf"
AMBER = "#fbbf24"
RED = "#fb7185"
FONT_DIR = Path("/usr/share/fonts/truetype/lato")

SHOTS = [
    {
        "kicker": "MICROSCOPY HACKATHON 3 · CHALLENGE 1.18",
        "title": "Can we trust the atoms?",
        "subtitle": "A cleaner image is not automatically a better measurement.",
        "visual": "audit",
        "voice": (
            "Atomic-resolution images tell us where projected atomic columns are. "
            "But when we denoise an image, we may shift a peak, merge two columns, "
            "suppress a weak one, or create one the raw data do not support. "
            "Can we trust the result?"
        ),
    },
    {
        "kicker": "METHOD",
        "title": "Same detector. Every change visible.",
        "subtitle": "Raw + enhanced → one-to-one matching → stable / moved / gained / lost",
        "visual": "pipeline",
        "voice": (
            "Our system runs the same local-max detector before and after enhancement, "
            "matches every pair one-to-one, and exposes four outcomes: stable, moved, "
            "gained, or lost."
        ),
    },
    {
        "kicker": "PROTOCOL",
        "title": "Frozen on synthetic validation only",
        "subtitle": "96 validation scenes · 404 test scenes · 12 variants grouped together",
        "visual": "split",
        "voice": (
            "Detector parameters are selected only on synthetic validation scenes. "
            "All noise variants stay together. Experimental references are never used "
            "for tuning or inference."
        ),
    },
    {
        "kicker": "SPATIAL RELIABILITY",
        "title": "Agreement becomes evidence",
        "subtitle": "Prominence + raw/enhanced geometry; enhancement-only detections get low reliability",
        "visual": "reliability",
        "voice": (
            "Each column gets a geometric reliability signal from prominence and "
            "raw-enhanced agreement. Enhancement-only detections receive low reliability. "
            "These are review flags, not probabilities."
        ),
    },
    {
        "kicker": "FULL SYNTHETIC TEST · 4,848 IMAGES",
        "title": "Better detection and localization together",
        "subtitle": "F1 0.9742 · matched error 0.4013 px · 0.124% failures at 50% coverage",
        "visual": "synthetic_results",
        "voice": (
            "On four thousand eight hundred forty-eight synthetic test images, the "
            "proposed method reaches F1 point nine seven four two, versus point nine "
            "five five eight for Gaussian. Matched position error falls from point four "
            "six one to point four zero one pixels. At half coverage, only point zero "
            "one two four percent of accepted images fail."
        ),
    },
    {
        "kicker": "EXPERIMENTAL TRANSFER",
        "title": "The gain transfers",
        "subtitle": "Raw 0.9436 · Gaussian 0.9274 · Proposed 0.9521",
        "visual": "experimental_results",
        "voice": (
            "On ten experimental images, the method also transfers: F1 point nine five "
            "two one, better than both starter baselines."
        ),
    },
    {
        "kicker": "FAILURE CASE",
        "title": "Not every failure is solved",
        "subtitle": "Extreme-noise scene: F1 0.1887 · correctly ranked as high risk",
        "visual": "failure",
        "voice": (
            "This extreme-noise scene has F1 point one eight eight seven. The image is "
            "correctly ranked as high risk. But a missing column is still not proof that "
            "an atom is absent."
        ),
    },
    {
        "kicker": "EXPERIMENTAL AUDIT",
        "title": "Disagreement is shown, not hidden",
        "subtitle": "725 stable · 14 moved · 0 gained · 26 lost",
        "visual": "experimental_audit",
        "voice": (
            "On experimental data, seven hundred twenty-five detections are stable, "
            "fourteen move by more than one pixel, none are gained, and twenty-six raw "
            "maxima are lost. The disagreement is visible instead of hidden."
        ),
    },
    {
        "kicker": "TIKSI",
        "title": "Open source · CPU-only · deterministic",
        "subtitle": "Coordinates + confidence + full coverage + uncertainty visible",
        "visual": "end",
        "voice": (
            "Everything is reproducible, open, and honest about what the data do not "
            "prove. Tiksi."
        ),
    },
]


def font(size, weight="Regular"):
    return ImageFont.truetype(str(FONT_DIR / f"Lato-{weight}.ttf"), size=size)


def fit_image(path, size):
    image = Image.open(path).convert("RGB")
    return ImageOps.contain(image, size, Image.Resampling.LANCZOS)


def draw_wrapped(draw, text, xy, max_width, fnt, fill, spacing=10):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def rounded_box(draw, box, fill, outline=None, radius=22, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def render_slide(shot, index, output):
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 12, HEIGHT), fill=TEAL)
    draw.text((70, 42), shot["kicker"], font=font(27, "Bold"), fill=TEAL)
    draw.text((70, 88), shot["title"], font=font(58, "Bold"), fill=FG)
    draw.text((70, 162), shot["subtitle"], font=font(31), fill=MUTED)

    visual = shot["visual"]
    content_top, content_bottom = 225, 890
    if visual == "audit":
        source = fit_image(
            SUBMISSION / "experimental" / "trustworthy.png",
            (WIDTH - 140, content_bottom - content_top),
        )
        image.paste(source, ((WIDTH - source.width) // 2, content_top + 10))
        # Emphasize the first two panels with translucent borders.
        draw.rectangle(
            (74, content_top + 8, 950, content_bottom), outline=AMBER, width=5
        )
    elif visual == "pipeline":
        labels = [
            ("RAW", "same detector", TEAL),
            ("ENHANCED", "same detector", TEAL),
            ("MATCH", "2 px · one-to-one", AMBER),
            ("AUDIT", "stable · moved\ngained · lost", RED),
        ]
        x = 100
        for i, (head, body, color) in enumerate(labels):
            rounded_box(draw, (x, 360, x + 360, 670), "#102238", color, 26, 4)
            draw.text((x + 34, 415), head, font=font(42, "Bold"), fill=color)
            draw.multiline_text((x + 34, 500), body, font=font(30), fill=FG, spacing=12)
            if i < len(labels) - 1:
                draw.text((x + 378, 485), "→", font=font(58, "Bold"), fill=MUTED)
            x += 445
    elif visual == "split":
        rounded_box(draw, (100, 320, 880, 730), "#102238", TEAL, 28, 4)
        draw.text((145, 375), "VALIDATION", font=font(42, "Bold"), fill=TEAL)
        draw.text((145, 465), "96 scenes", font=font(64, "Bold"), fill=FG)
        draw.text((145, 555), "1,152 images", font=font(38), fill=MUTED)
        draw.text((145, 620), "parameters + risk model", font=font(29), fill=FG)
        draw.text((935, 490), "→", font=font(76, "Bold"), fill=MUTED)
        rounded_box(draw, (1050, 320, 1830, 730), "#102238", AMBER, 28, 4)
        draw.text((1095, 375), "FROZEN TEST", font=font(42, "Bold"), fill=AMBER)
        draw.text((1095, 465), "404 scenes", font=font(64, "Bold"), fill=FG)
        draw.text((1095, 555), "4,848 images", font=font(38), fill=MUTED)
        draw.text(
            (1095, 620), "no tuning · all images reported", font=font(29), fill=FG
        )
    elif visual == "reliability":
        source = fit_image(
            SUBMISSION / "experimental" / "trustworthy.png",
            (WIDTH - 140, content_bottom - content_top),
        )
        image.paste(source, ((WIDTH - source.width) // 2, content_top + 10))
        draw.rectangle(
            (960, content_top + 8, 1850, content_bottom), outline=RED, width=5
        )
        rounded_box(draw, (1010, 720, 1800, 850), "#450a15", RED, 18, 3)
        draw.text(
            (1050, 755),
            "REVIEW FLAG ≠ PHYSICAL PROBABILITY",
            font=font(24, "Bold"),
            fill=RED,
        )
    elif visual in {"synthetic_results", "experimental_results"}:
        path = (
            SUBMISSION / "synthetic-test" / "results.png"
            if visual == "synthetic_results"
            else SUBMISSION / "experimental" / "results.png"
        )
        source = fit_image(path, (WIDTH - 160, content_bottom - content_top))
        image.paste(source, ((WIDTH - source.width) // 2, content_top + 15))
    elif visual == "failure":
        source = fit_image(
            SUBMISSION / "synthetic-test" / "worst_failure.png",
            (WIDTH - 140, content_bottom - content_top),
        )
        image.paste(source, ((WIDTH - source.width) // 2, content_top + 10))
    elif visual == "experimental_audit":
        source = fit_image(
            SUBMISSION / "experimental" / "trustworthy.png",
            (WIDTH - 140, content_bottom - content_top),
        )
        image.paste(source, ((WIDTH - source.width) // 2, content_top + 10))
    elif visual == "end":
        draw.text((160, 350), "Tiksi", font=font(150, "Black"), fill=TEAL)
        draw.text(
            (165, 545),
            "Can we trust the atoms?",
            font=font(62, "Bold"),
            fill=FG,
        )
        draw.text(
            (165, 650),
            "github.com/DL4EM/michack3-trustworthy-atoms",
            font=font(34),
            fill=MUTED,
        )
        draw.text(
            (165, 715), "team/trustworthy-atoms branch", font=font(30), fill=MUTED
        )

    # Footer and shot counter.
    draw.line((70, 955, 1850, 955), fill="#24364b", width=2)
    draw.text(
        (70, 980),
        "Measurement validity, not visual sharpness",
        font=font(27),
        fill=MUTED,
    )
    counter = f"{index + 1:02d} / {len(SHOTS):02d}"
    draw.text((1750, 980), counter, font=font(27, "Bold"), fill=TEAL)
    image.save(output)


def probe_duration(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(json.loads(result.stdout)["format"]["duration"])


def srt_time(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", default="en-US-JennyNeural")
    parser.add_argument("--rate", default="+8%")
    parser.add_argument("--work", type=Path, default=SUBMISSION / "video" / "work")
    args = parser.parse_args()

    work = args.work
    work.mkdir(parents=True, exist_ok=True)
    edge_tts = Path(sys.executable).with_name("edge-tts")
    if not edge_tts.exists():
        raise FileNotFoundError(
            "edge-tts must be installed in the active Python environment"
        )
    segments = []
    captions = []
    cumulative = 0.0
    voice_script = []

    for index, shot in enumerate(SHOTS, start=1):
        stem = f"{index:02d}"
        audio = work / f"{stem}.mp3"
        slide = work / f"{stem}.png"
        segment = work / f"{stem}.mp4"
        subprocess.run(
            [
                str(edge_tts),
                "--voice",
                args.voice,
                "--rate",
                args.rate,
                "--text",
                shot["voice"],
                "--write-media",
                str(audio),
                "--no-progress",
            ],
            check=True,
        )
        render_slide(shot, index - 1, slide)
        duration = probe_duration(audio) + 0.45
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-loop",
                "1",
                "-framerate",
                "30",
                "-i",
                str(slide),
                "-i",
                str(audio),
                "-t",
                f"{duration:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-r",
                "30",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-ar",
                "48000",
                str(segment),
            ],
            check=True,
        )
        captions.append(
            (
                srt_time(cumulative),
                srt_time(cumulative + duration),
                shot["voice"],
            )
        )
        voice_script.append(f"[{stem}] {shot['voice']}")
        cumulative += duration
        segments.append(segment)
        print(f"segment {stem}: {duration:.2f}s")

    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{segment.resolve()}'\n" for segment in segments))
    output = SUBMISSION / "video" / "tiksi-reto-1-18.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(output),
        ],
        check=True,
    )
    srt = SUBMISSION / "video" / "tiksi-reto-1-18.srt"
    srt.write_text(
        "\n\n".join(
            f"{index}\n{start} --> {end}\n{text}"
            for index, (start, end, text) in enumerate(captions, start=1)
        )
        + "\n"
    )
    (SUBMISSION / "video" / "voiceover.txt").write_text(
        "\n\n".join(voice_script) + "\n"
    )
    print(f"wrote {output} ({cumulative:.2f}s)")


if __name__ == "__main__":
    main()
