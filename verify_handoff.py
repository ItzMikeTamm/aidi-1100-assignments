"""Read-only parity check. Run from the repo root without any raw data."""
import hashlib
import json
from datetime import date
from pathlib import Path

import joblib
import pandas as pd
import sklearn

from features import features


def verify():
    root = Path("final")
    metadata = json.loads((root / "metadata.json").read_text())
    selection = json.loads((root / "selection.json").read_text())
    example = json.loads((root / "example.json").read_text())
    path = root / "model.joblib"
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["model_sha256"]:
        raise ValueError("Model checksum mismatch")
    if any(metadata[k] != v for k, v in selection.items()) or metadata["sklearn"] != sklearn.__version__:
        raise ValueError("Unexpected selection or environment")
    model = joblib.load(path)
    params = model.get_params()
    if any(params[k] != v for k, v in selection["params"].items()) or model["model"].random_state != selection["seed"]:
        raise ValueError("Model parameters differ")
    names = metadata["features"]
    raw = features(example["lot"], date.fromisoformat(example["date"]))
    selected = {key: raw[key] for key in names}
    if list(model.feature_names_in_) != names or list(example["features"]) != names or selected != example["features"]:
        raise ValueError("Ordered feature mismatch")
    probability = float(model.predict_proba(pd.DataFrame([selected]))[0, 1])
    label = int(probability >= metadata["threshold"])
    if probability != example["probability"] or label != example["class"]:
        raise ValueError("Prediction mismatch")
    print("PASS", metadata["version"], selected, probability, label)


if __name__ == "__main__":
    verify()
