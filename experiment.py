"""Run one saved development comparison. The only input partition is January–June."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import parallel_backend
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, roc_auc_score
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

from build import digest

DATA = Path("data/derived/development.csv")
CATEGORIES = ["zipcode", "bldgclass"]
AREAS = ["lotarea", "bldgarea", "area_per_unit"]


def pipeline(config):
    numeric = [key for key in config["features"] if key not in CATEGORIES]
    scaled = config["preprocessing"] == "log_scaled"
    groups = [("category", OneHotEncoder(handle_unknown="ignore"), CATEGORIES)]
    for key in numeric:
        # Every training date is in 2025, so median(age) = 2025 - median(yearbuilt).
        steps = [("fill", SimpleImputer(strategy="median"))]
        if scaled and key in AREAS:
            steps.append(("log", FunctionTransformer(np.log1p)))
        if scaled:
            steps.append(("scale", StandardScaler()))
        groups.append((key, Pipeline(steps), [key]))
    models = {
        "prior": DummyClassifier(strategy="prior"),
        "logistic": LogisticRegression(max_iter=2000),
        "forest": RandomForestClassifier(random_state=config["seed"], n_jobs=1),
    }
    return Pipeline([("prepare", ColumnTransformer(groups)), ("model", models[config["model"]])])


def folds(frame, months):
    month = frame.date.dt.month
    if months != [4, 5, 6] or not frame.date.between("2025-01-01", "2025-06-30").all():
        raise ValueError("Expected the approved January–June calendar")
    splits = [(np.flatnonzero(month < m), np.flatnonzero(month == m)) for m in months]
    if [(len(a), len(b)) for a, b in splits] != [(1820, 629), (2449, 662), (3111, 639)]:
        raise ValueError("Unexpected monthly counts")
    return splits


def overlap(frame):
    numeric = frame.drop(columns=CATEGORIES)
    flags = {}
    for method in ["pearson", "spearman"]:
        matrix = numeric.corr(method=method)
        for i, left in enumerate(numeric):
            for right in numeric.columns[i + 1:]:
                value = matrix.loc[left, right]
                if abs(value) >= 0.90:
                    flags.setdefault(f"{left}/{right}", {})[method] = round(value, 6)
    return flags


def run(config):
    fingerprint = digest(DATA)
    checks = json.loads(Path("checks.json").read_text())
    if fingerprint != checks["sha256"]["development"]:
        raise ValueError("Rebuild development data first")
    frame = pd.read_csv(DATA, parse_dates=["date"], dtype={"zipcode": str})
    splits = folds(frame, config["validation_months"])
    x, y = frame[config["features"]], frame.label
    estimator = pipeline(config)
    grid = {"model__" + k: v for k, v in config["grid"].items()}
    search = GridSearchCV(estimator, grid, scoring="roc_auc", cv=splits, refit=False,
                          n_jobs=config["workers"], error_score="raise")
    with parallel_backend("threading"):
        search.fit(x, y)
    scores = search.cv_results_
    trials = []
    for i, params in enumerate(scores["params"]):
        trials.append({"params": params, "mean_auc": round(float(scores["mean_test_score"][i]), 9),
                       "auc": [round(float(scores[f"split{k}_test_score"][i]), 9) for k in range(3)]})

    details = []
    for k, (train, valid) in enumerate(splits):
        # Refit the chosen settings on each earlier window for secondary metrics.
        model = clone(estimator).set_params(**search.best_params_)
        model.fit(x.iloc[train], y.iloc[train])
        prob = model.predict_proba(x.iloc[valid])[:, 1]
        truth = y.iloc[valid]
        auc = roc_auc_score(truth, prob)
        if not np.isclose(auc, scores[f"split{k}_test_score"][search.best_index_], atol=1e-10, rtol=0):
            raise ValueError("Fold replay differs from search")
        predicted = (prob >= config["threshold"]).astype(int)
        details.append({
            "month": config["validation_months"][k], "train": len(train), "validation": len(valid),
            "auc": round(float(auc), 9), "brier": round(float(brier_score_loss(truth, prob)), 9),
            "confusion": confusion_matrix(truth, predicted, labels=[0, 1]).tolist(),
            "rows_sha256": hashlib.sha256(frame.source_row.iloc[valid].to_numpy("<i8").tobytes()).hexdigest(),
            "probability_sha256_12dp": hashlib.sha256(np.round(prob, 12).astype("<f8").tobytes()).hexdigest(),
            "training_correlations_to_review": overlap(x.iloc[train]),
        })
    return {"development_sha256": fingerprint, "best": trials[search.best_index_],
            "mean_brier": round(float(np.mean([d["brier"] for d in details])), 9),
            "folds": details, "search": trials}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    config_text = args.config.read_text(encoding="utf8")
    config = json.loads(config_text)
    with threadpool_limits(limits=1):
        result = run(config)
    result["config_sha256"] = hashlib.sha256(config_text.encode("utf8")).hexdigest()
    output = args.config.with_suffix(".result.json")
    print(config["name"], result["best"], result["mean_brier"])
    if output.exists():
        if json.loads(output.read_text()) != result:
            raise ValueError("Results changed. Preserve the original and investigate.")
        print("Exact replay verified")
    else:
        temp = output.with_suffix(".tmp")
        temp.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        temp.replace(output)


if __name__ == "__main__":
    main()
