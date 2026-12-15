#!/usr/bin/env python3
"""Fit the image-level failure-risk model on synthetic validation scenes.

The fitted JSON is consumed by ``atoms_challenge.trustworthy`` and contains no
reference coordinates. All noise variants of a base scene stay in the same
cross-validation fold.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler

from atoms_challenge.baseline import predict
from atoms_challenge.data import read_manifest, read_sample
from atoms_challenge.metrics import localization_metrics
from atoms_challenge.trustworthy import (
    CONFIDENCE_FEATURES,
    DEFAULT_CONFIGS,
    audit_pair,
    image_features,
)


def collect(dataset, split):
    rows = read_manifest(dataset, split)
    features, labels, groups = [], [], []
    for row in rows:
        image, truth = read_sample(dataset, row)
        results = {
            method: predict(image, config.sigma, config.min_distance, config.threshold)
            for method, config in DEFAULT_CONFIGS.items()
        }
        paired = audit_pair(results["raw_matched"], results["enhanced"])
        score = localization_metrics(results["enhanced"]["xy"], truth, 2.0)
        features.append(image_features(image, results, paired))
        labels.append(float(score["f1"] < 0.8))
        groups.append(row["group_id"])
    return (
        np.asarray(features, dtype=float),
        np.asarray(labels, dtype=float),
        np.asarray(groups),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--split", default="validation")
    parser.add_argument("--regularization-c", type=float, default=0.3)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()

    x, y, groups = collect(args.data, args.split)
    splitter = StratifiedGroupKFold(
        n_splits=args.folds, shuffle=True, random_state=args.seed
    )
    out_of_fold = np.zeros(len(y), dtype=float)
    for train, validation in splitter.split(x, y, groups):
        scaler = StandardScaler().fit(x[train])
        model = LogisticRegression(
            C=args.regularization_c, max_iter=5000, solver="lbfgs"
        ).fit(scaler.transform(x[train]), y[train])
        out_of_fold[validation] = model.predict_proba(scaler.transform(x[validation]))[
            :, 1
        ]

    scaler = StandardScaler().fit(x)
    model = LogisticRegression(
        C=args.regularization_c, max_iter=5000, solver="lbfgs"
    ).fit(scaler.transform(x), y)
    artifact = {
        "schema_version": 1,
        "feature_names": CONFIDENCE_FEATURES,
        "mean": scaler.mean_.tolist(),
        "scale": scaler.scale_.tolist(),
        "coefficients": model.coef_[0].tolist(),
        "intercept": float(model.intercept_[0]),
        "confidence_semantics": (
            "1 - predicted probability that full-image F1 is below 0.8; "
            "larger means more reliable"
        ),
        "training": {
            "dataset": Path(args.data).name,
            "split": args.split,
            "n_images": len(y),
            "n_groups": len(set(groups)),
            "n_failure_images": int(y.sum()),
            "failure_prior": float(y.mean()),
            "regularization_c": args.regularization_c,
            "folds": args.folds,
            "seed": args.seed,
            "grouped_cross_validation": {
                "average_precision": float(average_precision_score(y, out_of_fold)),
                "roc_auc": float(roc_auc_score(y, out_of_fold)),
                "brier_score": float(brier_score_loss(y, out_of_fold)),
            },
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(artifact, indent=2) + "\n")
    print(json.dumps(artifact["training"], indent=2))


if __name__ == "__main__":
    main()
