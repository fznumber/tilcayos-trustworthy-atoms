"""Paired raw/enhanced atom audit with explicit spatial reliability signals.

The enhanced detector and all thresholds in this module are frozen from the
synthetic validation split. Experimental references are never used for tuning.
"""

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from .baseline import predict
from .data import read_manifest, read_sample
from .metrics import localization_metrics, match_coordinates
from .run import report, write_csv


@dataclass(frozen=True)
class DetectorConfig:
    sigma: float
    min_distance: int
    threshold: float


# Frozen on the nine synthetic validation scenes (108 correlated noise
# variants). The raw_default/gaussian_default pair is the starter's controlled
# comparison; raw_matched/enhanced isolates the proposed enhancement under the
# same detector settings.
DEFAULT_CONFIGS = {
    "raw_default": DetectorConfig(sigma=0.0, min_distance=4, threshold=0.25),
    "gaussian_default": DetectorConfig(sigma=1.0, min_distance=4, threshold=0.25),
    "raw_matched": DetectorConfig(sigma=0.0, min_distance=3, threshold=0.15),
    "enhanced": DetectorConfig(sigma=1.5, min_distance=3, threshold=0.15),
}
DEFAULT_AGREEMENT_TOLERANCE = 2.0
DEFAULT_MOVEMENT_TOLERANCE = 1.0
DEFAULT_CONFIDENCE_MODEL = Path(__file__).with_name("models") / "image_confidence.json"
CONFIDENCE_FEATURES = [
    "enhanced_count",
    "gaussian_count",
    "raw_count",
    "matched_raw_count",
    "enhanced_to_gaussian_ratio",
    "enhanced_to_raw_ratio",
    "stable_fraction",
    "moved_fraction",
    "gained_fraction",
    "lost_fraction",
    "displacement_mean",
    "displacement_median",
    "displacement_p90",
    "displacement_max",
    "enhanced_confidence",
    "gaussian_confidence",
    "raw_confidence",
    "matched_raw_confidence",
    "noise_mad",
    "gradient_mean",
    "gradient_p95",
    "laplacian_mean",
    "highfreq_rms",
    "intensity_skew",
    "intensity_std",
]


def _prediction_rows(image_id, method, result, confidences=None):
    confidences = result["confidence"] if confidences is None else confidences
    rows = [
        {
            "image_id": image_id,
            "method": method,
            "x": float(point[0]),
            "y": float(point[1]),
            "confidence": float(confidence),
            "image_confidence": float(result["image_confidence"]),
        }
        for point, confidence in zip(result["xy"], confidences)
    ]
    return rows or [
        {
            "image_id": image_id,
            "method": method,
            "x": "",
            "y": "",
            "confidence": "",
            "image_confidence": float(result["image_confidence"]),
        }
    ]


def write_enhanced_submission(path, predictions):
    """Write the proposed method as a standalone challenge prediction CSV."""
    fieldnames = ["image_id", "x", "y", "confidence", "image_confidence"]
    with Path(path).open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for prediction in predictions:
            if prediction["method"] != "enhanced":
                continue
            writer.writerow({key: prediction[key] for key in fieldnames})


def audit_pair(raw, enhanced, agreement_tolerance=2.0, movement_tolerance=1.0):
    """Pair enhanced detections with raw detections and classify each change.

    ``stable`` detections survive both views within the agreement radius and
    move no farther than the movement radius. ``moved`` detections survive but
    have a material coordinate shift, ``gained`` are introduced by enhancement,
    and ``lost`` raw detections disappear after enhancement.
    """
    if agreement_tolerance <= 0 or movement_tolerance < 0:
        raise ValueError(
            "Agreement tolerance must be positive and movement tolerance nonnegative"
        )
    pairs, distances = match_coordinates(
        enhanced["xy"], raw["xy"], tolerance=agreement_tolerance
    )
    raw_to_enhanced = {}
    enhanced_to_raw = {}
    changes = []
    enhanced_confidences = np.zeros(len(enhanced["xy"]), dtype=float)
    for (enhanced_index, raw_index), pair_distance in zip(pairs, distances):
        displacement = float(pair_distance)
        status = "stable" if displacement <= movement_tolerance else "moved"
        raw_to_enhanced[int(raw_index)] = int(enhanced_index)
        enhanced_to_raw[int(enhanced_index)] = int(raw_index)
        raw_xy = raw["xy"][raw_index]
        enhanced_xy = enhanced["xy"][enhanced_index]
        raw_confidence = float(raw["confidence"][raw_index])
        enhanced_confidence = float(enhanced["confidence"][enhanced_index])
        # Agreement is an uncertainty signal, not a probability. Unverified
        # enhancement-only detections receive a deliberately low value.
        agreement = max(0.0, 1.0 - displacement / agreement_tolerance)
        reliability = float(np.sqrt(enhanced_confidence * max(agreement, 1e-6)))
        enhanced_confidences[enhanced_index] = reliability
        changes.append(
            {
                "status": status,
                "raw_index": int(raw_index),
                "enhanced_index": int(enhanced_index),
                "raw_x": float(raw_xy[0]),
                "raw_y": float(raw_xy[1]),
                "enhanced_x": float(enhanced_xy[0]),
                "enhanced_y": float(enhanced_xy[1]),
                "displacement_px": displacement,
                "raw_confidence": raw_confidence,
                "enhanced_confidence": enhanced_confidence,
                "reliability": reliability,
            }
        )

    for enhanced_index, point in enumerate(enhanced["xy"]):
        if enhanced_index in enhanced_to_raw:
            continue
        enhanced_confidence = float(enhanced["confidence"][enhanced_index])
        reliability = 0.25 * enhanced_confidence
        enhanced_confidences[enhanced_index] = reliability
        changes.append(
            {
                "status": "gained",
                "raw_index": "",
                "enhanced_index": int(enhanced_index),
                "raw_x": "",
                "raw_y": "",
                "enhanced_x": float(point[0]),
                "enhanced_y": float(point[1]),
                "displacement_px": "",
                "raw_confidence": "",
                "enhanced_confidence": enhanced_confidence,
                "reliability": reliability,
            }
        )

    for raw_index, point in enumerate(raw["xy"]):
        if raw_index in raw_to_enhanced:
            continue
        changes.append(
            {
                "status": "lost",
                "raw_index": int(raw_index),
                "enhanced_index": "",
                "raw_x": float(point[0]),
                "raw_y": float(point[1]),
                "enhanced_x": "",
                "enhanced_y": "",
                "displacement_px": "",
                "raw_confidence": float(raw["confidence"][raw_index]),
                "enhanced_confidence": "",
                "reliability": 0.0,
            }
        )

    reliability = np.asarray(enhanced_confidences, dtype=float)
    agreement_fraction = (
        len(pairs) / len(enhanced["xy"]) if len(enhanced["xy"]) else 0.0
    )
    image_confidence = (
        float(np.median(reliability) * np.sqrt(agreement_fraction))
        if len(reliability)
        else 0.0
    )
    return {
        "changes": changes,
        "reliability": reliability,
        "image_confidence": image_confidence,
        "agreement_fraction": agreement_fraction,
        "stable": sum(c["status"] == "stable" for c in changes),
        "moved": sum(c["status"] == "moved" for c in changes),
        "gained": sum(c["status"] == "gained" for c in changes),
        "lost": sum(c["status"] == "lost" for c in changes),
    }


def image_features(image, results, paired):
    """Extract image-only features for the synthetic-trained failure ranker."""
    image = np.asarray(image, dtype=float)
    lo, hi = np.percentile(image, [1, 99])
    scaled = (image - lo) / max(hi - lo, 1e-12)
    residual = scaled - gaussian_filter(scaled, 1)
    noise = float(np.median(np.abs(residual - np.median(residual))) / 0.6745)
    gradient_y, gradient_x = np.gradient(scaled)
    gradient = np.hypot(gradient_x, gradient_y)
    laplacian = np.hypot(*np.gradient(gradient))
    high_frequency = scaled - gaussian_filter(scaled, 1)
    centered = scaled - scaled.mean()
    variance = float(np.mean(centered**2))
    skewness = float(np.mean(centered**3) / variance**1.5) if variance > 1e-12 else 0.0
    changes = paired["changes"]
    statuses = [change["status"] for change in changes]
    displacements = np.asarray(
        [
            float(change["displacement_px"])
            for change in changes
            if change["status"] in {"stable", "moved"}
        ],
        dtype=float,
    )
    enhanced_count = len(results["enhanced"]["xy"])
    gaussian_count = len(results["gaussian_default"]["xy"])
    raw_count = len(results["raw_default"]["xy"])
    matched_raw_count = len(results["raw_matched"]["xy"])
    stable = statuses.count("stable")
    moved = statuses.count("moved")
    gained = statuses.count("gained")
    lost = statuses.count("lost")
    features = {
        "enhanced_count": enhanced_count,
        "gaussian_count": gaussian_count,
        "raw_count": raw_count,
        "matched_raw_count": matched_raw_count,
        "enhanced_to_gaussian_ratio": enhanced_count / max(gaussian_count, 1),
        "enhanced_to_raw_ratio": enhanced_count / max(raw_count, 1),
        "stable_fraction": stable / max(enhanced_count, 1),
        "moved_fraction": moved / max(enhanced_count, 1),
        "gained_fraction": gained / max(enhanced_count, 1),
        "lost_fraction": lost / max(matched_raw_count, 1),
        "displacement_mean": float(displacements.mean()) if len(displacements) else 0.0,
        "displacement_median": float(np.median(displacements))
        if len(displacements)
        else 0.0,
        "displacement_p90": float(np.percentile(displacements, 90))
        if len(displacements)
        else 0.0,
        "displacement_max": float(displacements.max()) if len(displacements) else 0.0,
        "enhanced_confidence": float(paired["image_confidence"]),
        "gaussian_confidence": float(results["gaussian_default"]["image_confidence"]),
        "raw_confidence": float(results["raw_default"]["image_confidence"]),
        "matched_raw_confidence": float(results["raw_matched"]["image_confidence"]),
        "noise_mad": noise,
        "gradient_mean": float(gradient.mean()),
        "gradient_p95": float(np.percentile(gradient, 95)),
        "laplacian_mean": float(laplacian.mean()),
        "highfreq_rms": float(np.sqrt(np.mean(high_frequency**2))),
        "intensity_skew": skewness,
        "intensity_std": float(scaled.std()),
    }
    return np.asarray([features[name] for name in CONFIDENCE_FEATURES], dtype=float)


def load_confidence_model(path=DEFAULT_CONFIDENCE_MODEL):
    path = Path(path)
    if not path.exists():
        return None
    model = json.loads(path.read_text())
    if model.get("feature_names") != CONFIDENCE_FEATURES:
        raise ValueError(f"Confidence model feature contract mismatch: {path}")
    for key in ["mean", "scale", "coefficients"]:
        values = np.asarray(model[key], dtype=float)
        if values.shape != (len(CONFIDENCE_FEATURES),) or not np.isfinite(values).all():
            raise ValueError(f"Invalid confidence model parameter {key!r}: {path}")
    if not np.isfinite(float(model["intercept"])):
        raise ValueError(f"Invalid confidence model intercept: {path}")
    return model


def confidence_from_model(features, model):
    """Return reliability in [0, 1], where larger means less predicted failure."""
    if model is None:
        return None
    features = np.asarray(features, dtype=float)
    mean = np.asarray(model["mean"], dtype=float)
    scale = np.asarray(model["scale"], dtype=float)
    coefficients = np.asarray(model["coefficients"], dtype=float)
    if not np.isfinite(features).all():
        raise ValueError("Confidence features must be finite")
    z = float(np.dot((features - mean) / scale, coefficients) + model["intercept"])
    z = float(np.clip(z, -40, 40))
    failure_probability = 1.0 / (1.0 + np.exp(-z))
    return float(np.clip(1.0 - failure_probability, 0.0, 1.0))


def run_trustworthy(
    dataset,
    out="outputs/trustworthy",
    split="test",
    tolerance=2.0,
    sigma=DEFAULT_CONFIGS["enhanced"].sigma,
    min_distance=DEFAULT_CONFIGS["enhanced"].min_distance,
    threshold=DEFAULT_CONFIGS["enhanced"].threshold,
    agreement_tolerance=DEFAULT_AGREEMENT_TOLERANCE,
    movement_tolerance=DEFAULT_MOVEMENT_TOLERANCE,
    confidence_model=DEFAULT_CONFIDENCE_MODEL,
):
    """Run the frozen method and write predictions plus a paired-change audit."""
    if sigma < 0 or min_distance < 1 or not 0 <= threshold <= 1:
        raise ValueError("sigma>=0, min_distance>=1 and 0<=threshold<=1 required")
    rows = read_manifest(dataset, split)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    configs = {
        **DEFAULT_CONFIGS,
        "enhanced": DetectorConfig(sigma, min_distance, threshold),
    }
    confidence_model_data = load_confidence_model(confidence_model)
    metrics, predictions, changes = [], [], []
    examples = {}
    for row in rows:
        image, truth = read_sample(dataset, row)
        results = {
            method: predict(image, config.sigma, config.min_distance, config.threshold)
            for method, config in configs.items()
        }
        paired = audit_pair(
            results["raw_matched"],
            results["enhanced"],
            agreement_tolerance,
            movement_tolerance,
        )
        enhanced_result = dict(results["enhanced"])
        geometric_image_confidence = paired["image_confidence"]
        enhanced_result["image_confidence"] = geometric_image_confidence
        if confidence_model_data is not None:
            features = image_features(image, results, paired)
            enhanced_result["image_confidence"] = confidence_from_model(
                features, confidence_model_data
            )
        method_results = {
            **results,
            "enhanced": enhanced_result,
        }
        pixel = float(row["pixel_size_nm"]) if row["pixel_size_nm"] else None
        for method, result in method_results.items():
            metrics.append(
                {
                    "image_id": row["image_id"],
                    "group_id": row["group_id"],
                    "noise_level": row["noise_level"],
                    "domain": row["domain"],
                    "method": method,
                    "image_confidence": result["image_confidence"],
                    **localization_metrics(result["xy"], truth, tolerance, pixel),
                }
            )
            confidences = (
                paired["reliability"] if method == "enhanced" else result["confidence"]
            )
            predictions.extend(
                _prediction_rows(row["image_id"], method, result, confidences)
            )
        for change in paired["changes"]:
            changes.append({"image_id": row["image_id"], **change})
        examples[row["image_id"]] = {
            "image": image,
            "truth": truth,
            "results": method_results,
            "paired": paired,
            "row": row,
        }

    metadata = json.loads((Path(dataset) / "metadata.json").read_text())
    summary = report(
        metrics,
        out,
        {
            "dataset": metadata,
            "split": split,
            "matching_tolerance_px": tolerance,
            "method_parameters": {
                method: {
                    "sigma": config.sigma,
                    "min_distance": config.min_distance,
                    "threshold": config.threshold,
                }
                for method, config in configs.items()
            },
            "agreement_tolerance_px": agreement_tolerance,
            "movement_tolerance_px": movement_tolerance,
            "confidence_note": (
                "Enhanced image confidence ranks predicted failure risk; it is not a "
                "calibrated physical probability. Per-column reliability is geometric. "
                "Synthetic validation scenes were used for freezing; experimental "
                "references were not used for tuning."
            ),
            "confidence_model": (
                {
                    "file": Path(confidence_model).name,
                    "sha256": hashlib.sha256(
                        Path(confidence_model).read_bytes()
                    ).hexdigest(),
                    "training": confidence_model_data.get("training", {}),
                }
                if confidence_model_data is not None
                else None
            ),
        },
    )
    change_counts = {
        status: sum(change["status"] == status for change in changes)
        for status in ["stable", "moved", "gained", "lost"]
    }
    displacements = [
        float(change["displacement_px"])
        for change in changes
        if change["status"] in {"stable", "moved"}
    ]
    summary["paired_enhancement_audit"] = {
        "comparison": "raw_matched versus enhanced (same detector settings)",
        "counts": change_counts,
        "displacement_px": {
            "mean": float(np.mean(displacements)) if displacements else None,
            "median": float(np.median(displacements)) if displacements else None,
            "maximum": float(np.max(displacements)) if displacements else None,
        },
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
    write_csv(out / "predictions.csv", predictions)
    write_enhanced_submission(out / "predictions_enhanced.csv", predictions)
    write_csv(out / "changes.csv", changes)
    plot_trustworthy(examples, summary, out / "trustworthy.png", selection="changes")
    plot_trustworthy(examples, summary, out / "worst_failure.png", selection="failure")
    plot_results(summary, out / "results.png")
    return summary


def plot_results(summary, path):
    """Plot full-coverage quality, selective failure rate, and localization error."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    methods = list(summary["methods"])
    colors = ["#94a3b8", "#0d9488", "#f97316", "#7c3aed"]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4), constrained_layout=True)
    f1 = [summary["methods"][method]["all_images"]["f1"] for method in methods]
    axes[0].bar(methods, f1, color=colors[: len(methods)])
    axes[0].set_ylim(0, 1.02)
    axes[0].set_title("Full-coverage F1")
    axes[0].tick_params(axis="x", rotation=25)

    for method, color in zip(methods, colors):
        curve = summary["methods"][method]["selective"]
        axes[1].plot(
            [row["coverage"] for row in curve],
            [row["accepted_failure_rate"] for row in curve],
            "o-",
            label=method,
            color=color,
        )
    axes[1].set(
        xlabel="Accepted image coverage",
        ylabel="Fraction with F1 < 0.8",
        xlim=(0, 1.02),
        ylim=(0, max(0.05, axes[1].get_ylim()[1])),
        title="Reliability versus coverage",
    )
    axes[1].legend(fontsize=8)

    errors = [
        summary["methods"][method]["all_images"]["mean_error_px"] for method in methods
    ]
    axes[2].bar(methods, errors, color=colors[: len(methods)])
    axes[2].set_title("Mean matched error (px)")
    axes[2].tick_params(axis="x", rotation=25)
    fig.suptitle("Full coverage and selective reliability")
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_trustworthy(examples, summary, path, selection="changes"):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if not examples:
        return
    if selection == "failure":
        # The lowest-F1 image is the most relevant failure visualization.
        example = min(
            examples.values(),
            key=lambda item: localization_metrics(
                item["results"]["enhanced"]["xy"], item["truth"]
            )["f1"],
        )
    elif selection == "changes":
        # Show the image with the most enhancement-induced changes; it contains
        # the most informative stable/moved/gained/lost examples.
        example = max(
            examples.values(),
            key=lambda item: (
                item["paired"]["gained"]
                + item["paired"]["lost"]
                + item["paired"]["moved"]
            ),
        )
    else:
        raise ValueError(f"Unknown plot selection: {selection}")
    image = example["image"]
    truth = example["truth"]
    raw = example["results"]["raw_default"]
    enhanced = example["results"]["enhanced"]
    paired = example["paired"]
    fig, axes = plt.subplots(1, 4, figsize=(18, 5), constrained_layout=True)

    axes[0].imshow(image, cmap="gray")
    if len(raw["xy"]):
        axes[0].scatter(raw["xy"][:, 0], raw["xy"][:, 1], s=12, c="deepskyblue")
    axes[0].set_title("Original + raw detections")

    axes[1].imshow(enhanced["processed"], cmap="gray")
    if len(enhanced["xy"]):
        axes[1].scatter(enhanced["xy"][:, 0], enhanced["xy"][:, 1], s=12, c="magenta")
    axes[1].set_title("Enhanced + proposed detections")

    axes[2].imshow(enhanced["processed"], cmap="gray")
    colors = {"stable": "#2ca02c", "moved": "#ffbf00", "gained": "#e41a1c"}
    for status, color in colors.items():
        points = [
            (c["enhanced_x"], c["enhanced_y"])
            for c in paired["changes"]
            if c["status"] == status
        ]
        if points:
            xy = np.asarray(points)
            axes[2].scatter(xy[:, 0], xy[:, 1], s=25, c=color, label=status)
    lost = [
        (c["raw_x"], c["raw_y"]) for c in paired["changes"] if c["status"] == "lost"
    ]
    if lost:
        xy = np.asarray(lost)
        axes[2].scatter(
            xy[:, 0],
            xy[:, 1],
            s=25,
            facecolors="none",
            edgecolors="#00ffff",
            label="lost",
        )
    axes[2].legend(fontsize=8, loc="best")

    axes[3].imshow(enhanced["processed"], cmap="gray")
    if len(enhanced["xy"]):
        scatter = axes[3].scatter(
            enhanced["xy"][:, 0],
            enhanced["xy"][:, 1],
            s=30,
            c=paired["reliability"],
            cmap="viridis",
            vmin=0,
            vmax=1,
        )
        fig.colorbar(
            scatter, ax=axes[3], fraction=0.046, label="reliability (not probability)"
        )
    unreliable = [
        (c["enhanced_x"], c["enhanced_y"])
        for c in paired["changes"]
        if c["status"] == "gained"
        or (c["status"] == "moved" and c["reliability"] < 0.5)
    ]
    if unreliable:
        xy = np.asarray(unreliable)
        axes[3].scatter(
            xy[:, 0],
            xy[:, 1],
            s=70,
            facecolors="none",
            edgecolors="red",
            linewidths=1.5,
        )
    axes[3].set_title("Reliability + flagged regions")

    for ax in axes[:3]:
        if len(truth):
            ax.scatter(
                truth[:, 0],
                truth[:, 1],
                s=55,
                facecolors="none",
                edgecolors="white",
                linewidths=0.6,
            )
        ax.set_axis_off()
    axes[3].set_axis_off()
    fig.suptitle(
        f"{example['row']['image_id']} · white circles: approximate references · "
        "paired raw/enhanced audit"
    )
    fig.savefig(path, dpi=160)
    plt.close(fig)
