import csv

import numpy as np

from atoms_challenge.data import read_manifest
from atoms_challenge.run import evaluate
from atoms_challenge.trustworthy import (
    CONFIDENCE_FEATURES,
    audit_pair,
    confidence_from_model,
    load_confidence_model,
    run_trustworthy,
)


def _result(xy, confidence):
    return {
        "xy": np.asarray(xy, dtype=float).reshape(-1, 2),
        "confidence": np.asarray(confidence, dtype=float),
        "image_confidence": float(np.median(confidence)) if len(confidence) else 0.0,
        "processed": np.zeros((32, 32)),
    }


def test_audit_classifies_stable_moved_gained_and_lost():
    raw = _result([[0, 0], [10, 0]], [0.8, 0.7])
    enhanced = _result([[20, 0], [1.5, 0], [10.5, 0]], [0.6, 0.9, 0.8])
    result = audit_pair(raw, enhanced, agreement_tolerance=2.0, movement_tolerance=1.0)
    assert result["stable"] == 1
    assert result["moved"] == 1
    assert result["gained"] == 1
    assert result["lost"] == 0
    assert len(result["reliability"]) == 3
    # Reliability must stay aligned with enhanced detection order even when a
    # gained detection appears before the matched detections.
    assert (
        result["reliability"][2] > result["reliability"][1] > result["reliability"][0]
    )
    assert 0 <= result["image_confidence"] <= 1


def test_frozen_confidence_model_has_valid_contract():
    model = load_confidence_model()
    assert model is not None
    assert model["feature_names"] == CONFIDENCE_FEATURES
    score = confidence_from_model(np.zeros(len(CONFIDENCE_FEATURES)), model)
    assert 0 <= score <= 1


def test_trustworthy_run_is_complete_and_scorer_compatible(tmp_path):
    from atoms_challenge.prepare import demo

    dataset = demo(tmp_path / "demo")
    summary = run_trustworthy(dataset, tmp_path / "trustworthy", split="test")
    assert set(summary["methods"]) == {
        "raw_default",
        "gaussian_default",
        "raw_matched",
        "enhanced",
    }
    rows = read_manifest(dataset, "test")
    with (tmp_path / "trustworthy/predictions.csv").open(newline="") as fh:
        predictions = list(csv.DictReader(fh))
    for method in summary["methods"]:
        assert {p["image_id"] for p in predictions if p["method"] == method} == {
            row["image_id"] for row in rows
        }
    scored = evaluate(
        dataset,
        tmp_path / "trustworthy/predictions.csv",
        tmp_path / "scored",
        split="test",
        method="enhanced",
    )
    assert scored["methods"]["enhanced"]["all_images"]["n_images"] == len(rows)
    submission = evaluate(
        dataset,
        tmp_path / "trustworthy/predictions_enhanced.csv",
        tmp_path / "scored-submission",
        split="test",
    )
    assert (
        submission["methods"]["participant"]["all_images"]
        == scored["methods"]["enhanced"]["all_images"]
    )
    assert (tmp_path / "trustworthy/changes.csv").exists()
    assert (tmp_path / "trustworthy/trustworthy.png").stat().st_size > 1000
    assert (tmp_path / "trustworthy/worst_failure.png").stat().st_size > 1000
    assert (tmp_path / "trustworthy/results.png").stat().st_size > 1000
