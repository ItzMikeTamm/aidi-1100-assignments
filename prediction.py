"""Read-only Queens lot lookup and inference using the frozen A4 pipeline."""
import hashlib
import json
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from features import features
from import_lots import DATABASE, normalize


@lru_cache(maxsize=1)
def handoff():
    metadata = json.loads(Path("final/metadata.json").read_text())
    path = Path("final/model.joblib")
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["model_sha256"]:
        raise ValueError("Model checksum mismatch")
    model = joblib.load(path)
    if list(model.feature_names_in_) != metadata["features"]:
        raise ValueError("Unexpected model inputs")
    return model, metadata


def lookup(address):
    street, zipcode = normalize(address)
    query = "SELECT * FROM lots WHERE address = ?"
    params = [street]
    if zipcode:
        query += " AND zipcode = ?"
        params.append(zipcode)
    with closing(sqlite3.connect(DATABASE.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        if db.execute("SELECT version FROM source").fetchone()[0] != handoff()[1]["pluto_version"]:
            raise ValueError("Wrong PLUTO version")
        return db.execute(query + " LIMIT 2", params).fetchall()


def model_inputs(lot, sale_date):
    values = features(lot, sale_date)
    return {key: values[key] for key in handoff()[1]["features"]}


def predict(lot, sale_date):
    model, metadata = handoff()
    inputs = pd.DataFrame([model_inputs(lot, sale_date)])
    probability = float(model.predict_proba(inputs)[0, 1])
    return {
        "probability": probability,
        "class": int(probability >= metadata["threshold"]),
        "model_version": metadata["version"],
        "pluto_version": metadata["pluto_version"],
        "bbl": lot["bbl"],
    }
