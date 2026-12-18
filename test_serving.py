"""Run against the imported snapshot. Set API_URL to also target a live server."""
import json
import math
import os
import sqlite3
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import pandas as pd
from fastapi.testclient import TestClient

from assignment2 import app
from import_lots import import_rows
from prediction import handoff, lookup, model_inputs

EXAMPLE = json.loads(Path("final/example.json").read_text())
ADDRESS = "40-04 201 Street, Queens, NY 11361"


class ServingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        url = os.environ.get("API_URL")
        cls.client = httpx.Client(base_url=url, timeout=30) if url else TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def post(self, address, day="2025-01-02"):
        return self.client.post("/predict", json={"address": address, "sale_date": day})

    def test_feature_parity(self):
        lot, = lookup(ADDRESS)
        inputs = model_inputs(lot, date.fromisoformat(EXAMPLE["date"]))
        self.assertEqual(list(inputs), list(EXAMPLE["features"]))
        self.assertEqual(inputs, EXAMPLE["features"])

    def test_missing_year(self):
        lot = dict(lookup(ADDRESS)[0], yearbuilt=None)
        inputs = model_inputs(lot, date(2025, 1, 2))
        self.assertTrue(math.isnan(inputs["age"]))
        model, metadata = handoff()
        imputer = model["prepare"].named_transformers_["age"]
        self.assertEqual(imputer.transform(pd.DataFrame([inputs])[["age"]])[0, 0],
                         2025 - metadata["median_yearbuilt"])

    def test_saved_prediction(self):
        for address in [ADDRESS, " 40-04  201 st. ", "40-04 201 STREET 11361"]:
            response = self.post(address)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {
                "probability": EXAMPLE["probability"], "class": EXAMPLE["class"],
                "model_version": "queens-rf-1.0", "pluto_version": "24v2", "bbl": "4062030042",
            })

    def test_problem_addresses(self):
        missing = self.post("999-99 Example Street")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json(), {"detail": "No Queens lot found. Check the street number, name and ZIP."})
        ambiguous = self.post("131-03 131 Street")
        self.assertEqual(ambiguous.status_code, 409)
        self.assertEqual(ambiguous.json(), {"detail": "Multiple Queens lots match. Add a ZIP or check the full address."})
        self.assertEqual(self.post("131-03 131 ST 11356").json()["bbl"], "4039830042")
        self.assertEqual(self.post("   ").status_code, 422)

    def test_invalid_dates(self):
        for day in ("2025-02-30", "2026-01-01", "2025/01/01", 1735776000):
            response = self.post("40-04 201 Street", day)
            self.assertEqual(response.status_code, 422)
            self.assertEqual(response.json(), {"detail": "Use a valid 2025 sale date in YYYY-MM-DD format."})

    def test_add(self):
        self.assertEqual(self.client.get("/add?a=4&b=5").json(), {"sum": 9})


class ImportTests(unittest.TestCase):
    def test_reject_and_repeat(self):
        good = dict(EXAMPLE["lot"], bbl="4062030042", version="24v2")
        bad = dict(good, lot="43", bbl="4062030043", lotarea="-1")
        rows = [(1, good), (2, bad), (3, good), (4, dict(good, zipcode="123"))]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.sqlite"
            for _ in range(2):
                self.assertEqual(import_rows(rows, path), (1, 3))
                with closing(sqlite3.connect(path)) as db:
                    self.assertEqual(db.execute("SELECT bbl FROM lots").fetchall(), [("4062030042",)])
                log = path.with_suffix(".rejects.csv").read_text()
                self.assertIn("4062030043,lotarea must be finite and nonnegative", log)
                self.assertIn("five-digit ZIP", log)
                self.assertIn("UNIQUE constraint failed", log)
            with self.assertRaises(ValueError):
                import_rows([(2, bad)], path)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM lots").fetchone()[0], 1)
