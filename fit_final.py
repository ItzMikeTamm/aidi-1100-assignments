"""Rebuild the selected model from development rows only."""
import json
from pathlib import Path

import joblib
import pandas as pd
import sklearn

from build import digest, read_lots, read_sales
from experiment import DATA, pipeline
from features import features


def fit():
    root = Path("final")
    choice = json.loads((root / "selection.json").read_text())
    result = json.loads(Path("experiments/without_ratio.result.json").read_text())
    if choice["params"] != result["best"]["params"] or digest(DATA) != result["development_sha256"]:
        raise ValueError("Unexpected settings or development data")
    frame = pd.read_csv(DATA, dtype={"zipcode": str})
    if len(frame) != 3750 or not frame.date.between(*choice["training_range"]).all():
        raise ValueError("Invalid training dates or size")
    keys = choice["features"]
    model = pipeline(choice).set_params(**choice["params"])
    model.fit(frame[keys], frame.label)

    # Recover the first development sale's raw lot without using its price as an input.
    row = frame.iloc[0]
    day, _, key, _ = next(s for s in read_sales()
                          if s[0].isoformat() == row.date and s[1] == row.source_row)
    lot = read_lots({key})[key]
    fields = ["borough", "block", "lot", "address", "zipcode", "bldgclass",
              "lotarea", "bldgarea", "unitstotal", "yearbuilt"]
    raw = {field: lot[field] for field in fields}
    values = features(raw, day)
    selected = {name: values[name] for name in keys}
    if selected != row[keys].to_dict():
        raise ValueError("Example differs from training row")
    probability = float(model.predict_proba(frame[keys].iloc[:1])[0, 1])
    example = {"source_row": int(row.source_row), "date": row.date, "lot": raw,
               "features": selected, "probability": probability,
               "class": int(probability >= choice["threshold"])}
    joblib.dump(model, root / "model.joblib", compress=3)
    median_age = model["prepare"].named_transformers_["age"]["fill"].statistics_[0]
    metadata = {**choice, "sklearn": sklearn.__version__, "training_rows": len(frame),
                "training_sha256": digest(DATA), "median_yearbuilt": 2025 - float(median_age),
                "model_sha256": digest(root / "model.joblib")}
    for name, data in [("metadata", metadata), ("example", example)]:
        (root / f"{name}.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(metadata, example)


if __name__ == "__main__":
    fit()
