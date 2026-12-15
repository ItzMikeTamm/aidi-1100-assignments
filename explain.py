"""Exact interventional SHAP over the six original inputs and a sampled background."""
import json
from math import comb
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from build import OUT, digest


def explain():
    root = Path("final")
    meta = json.loads((root / "metadata.json").read_text())
    source = OUT / "development.csv"
    if digest(source) != meta["training_sha256"] or digest(root / "model.joblib") != meta["model_sha256"]:
        raise ValueError("Model or development data changed")
    model = joblib.load(root / "model.joblib")
    frame = pd.read_csv(source, dtype={"zipcode": str})
    names = meta["features"]
    # Draw disjoint monthly samples. Explain the parity example separately.
    pool = frame.iloc[1:]
    sample = pool.groupby(pool.date.str[:7]).sample(n=30, random_state=meta["seed"])
    rank = sample.groupby(sample.date.str[:7]).cumcount()
    background = sample[rank < 10]
    cases = pd.concat([frame.iloc[:1], sample[rank >= 10]])
    n = len(names)
    size = len(background)
    baseline = background[names].to_numpy()
    repeated = np.repeat(cases[names].to_numpy(), size, axis=0)
    values = np.empty((1 << n, len(cases)))
    for mask in range(1 << n):
        # Keep the coalition from the case and fill remaining fields from real lots.
        hybrid = np.tile(baseline, (len(cases), 1))
        for j in range(n):
            if mask & (1 << j):
                hybrid[:, j] = repeated[:, j]
        inputs = pd.DataFrame(hybrid, columns=names).astype(frame[names].dtypes)
        values[mask] = model.predict_proba(inputs)[:, 1].reshape(len(cases), size).mean(axis=1)

    contributions = np.zeros((len(cases), n))
    for j in range(n):
        bit = 1 << j
        for mask in range(1 << n):
            if mask & bit:
                continue
            weight = 1 / (n * comb(n - 1, mask.bit_count()))
            contributions[:, j] += weight * (values[mask | bit] - values[mask])
    predictions = model.predict_proba(cases[names])[:, 1]
    error = np.abs(values[0] + contributions.sum(axis=1) - predictions)
    if error.max() > 1e-10:
        raise ValueError("SHAP contributions failed to reconstruct predictions")
    result = {
        "model_sha256": meta["model_sha256"], "baseline": float(values[0, 0]),
        "background_source_rows": background.source_row.tolist(),
        "mean_absolute_excluding_example": dict(zip(names, np.abs(contributions[1:]).mean(axis=0).tolist())),
        "max_reconstruction_error": float(error.max()),
        "cases": [{"source_row": int(row), "probability": float(prob), "contributions": dict(zip(names, phi.tolist()))}
                  for row, prob, phi in zip(cases.source_row, predictions, contributions)],
    }
    (root / "shap.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["baseline"], result["mean_absolute_excluding_example"], result["cases"][0], error.max())


if __name__ == "__main__":
    explain()
