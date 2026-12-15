"""One authorized evaluation. The committed report blocks future scoring."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, confusion_matrix, roc_auc_score

from build import OUT, digest


def bin_counts(values, edges):
    counts = np.histogram(values.dropna(), bins=[-np.inf, *edges, np.inf])[0]
    return np.append(counts, values.isna().sum())


def evaluate():
    root = Path("final")
    report = root / "holdout.json"
    if report.exists():
        raise SystemExit("Evaluation already recorded. Read final/holdout.json.")
    meta = json.loads((root / "metadata.json").read_text())
    choice = json.loads((root / "selection.json").read_text())
    if any(meta[k] != v for k, v in choice.items()) or digest(root / "model.joblib") != meta["model_sha256"]:
        raise ValueError("Frozen selection mismatch")
    model = joblib.load(root / "model.joblib")
    hashes = json.loads(Path("checks.json").read_text())["sha256"]
    dev_path = OUT / "development.csv"
    if digest(dev_path) != meta["training_sha256"]:
        raise ValueError("Development data changed")
    dev = pd.read_csv(dev_path)
    bins = {key: np.unique(dev[key].quantile(np.arange(1, 10) / 10)).tolist()
            for key in meta["psi"]}

    path = OUT / "holdout.csv"
    if digest(path) != hashes["holdout"]:
        raise ValueError("Unexpected holdout file")
    test = pd.read_csv(path, dtype={"zipcode": str})
    if len(test) != 4144 or not test.date.between("2025-07-01", "2025-12-31").all():
        raise ValueError("Unexpected holdout dates or size")
    shifts = {}
    for key, edges in bins.items():
        earlier = bin_counts(dev[key], edges)
        later = bin_counts(test[key], edges)
        p = (earlier + 0.5) / (earlier.sum() + 0.5 * len(earlier))
        q = (later + 0.5) / (later.sum() + 0.5 * len(later))
        shifts[key] = {"edges": edges, "development": earlier.tolist(), "holdout": later.tolist(),
                       "psi": float(((q - p) * np.log(q / p)).sum())}

    # Exclusive creation reserves the single evaluation even for concurrent callers.
    with report.open("x") as stream:
        prob = model.predict_proba(test[meta["features"]])[:, 1]
        pred = (prob >= meta["threshold"]).astype(int)
        result = {"model_sha256": meta["model_sha256"], "holdout_sha256": hashes["holdout"],
                  "threshold": meta["threshold"], "rows": len(test),
                  "development_share": float(dev.label.mean()), "holdout_share": float(test.label.mean()),
                  "roc_auc": float(roc_auc_score(test.label, prob)),
                  "brier": float(brier_score_loss(test.label, prob)),
                  "confusion": confusion_matrix(test.label, pred, labels=[0, 1]).tolist(),
                  "distributions": shifts}
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(result)


if __name__ == "__main__":
    evaluate()
