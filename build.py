"""Rebuild the two chronological partitions and record aggregate checks."""
import csv
import hashlib
import io
import json
from bisect import bisect_left
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import median
from zipfile import ZipFile

import openpyxl
import pandas as pd

from features import FEATURES, features

RAW = Path("data/raw")
OUT = Path("data/derived")
SOURCES = {
    "2024_queens.xlsx": "2a4dd2e74b663a5326463a1caa60b69c8a88164600e2c62f2992121a61a128b4",
    "2025_queens.xlsx": "98fd6174560c1d4f8e8c2ac7cf39f5125cb6f90ffd678bf19c18f28c83fe1164",
    "nyc_pluto_24v2_csv.zip": "10d784eb19ef42d8158b6e5be2e52eac493278e92aa92da9ada5f2c28b8c959e",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_sales():
    sales = []
    for year in (2024, 2025):
        workbook = openpyxl.load_workbook(RAW / f"{year}_queens.xlsx", read_only=True, data_only=True)
        rows = workbook.active.iter_rows(min_row=7, values_only=True)
        headers = next(rows)
        for number, values in enumerate(rows, 8):
            row = dict(zip(headers, values))
            if str(row["BUILDING CLASS CATEGORY"]).strip()[:2] not in {"01", "02", "03"}:
                continue
            price = float(row["SALE PRICE"] or 0)
            if price >= 10000 and int(row["BOROUGH"]) == 4:
                key = (int(row["BLOCK"]), int(row["LOT"]))
                sales.append((row["SALE DATE"].date(), number, key, price))
        workbook.close()
    return sorted(sales)


def read_lots(keys):
    lots = {}
    with ZipFile(RAW / "nyc_pluto_24v2_csv.zip") as archive:
        with archive.open("pluto_24v2.csv") as stream:
            rows = csv.reader(io.TextIOWrapper(stream, encoding="latin1"))
            headers = next(rows)
            for values in rows:
                if values[0] != "QN":
                    continue
                key = (int(values[1]), int(values[2]))
                if key not in keys:
                    continue
                lot = dict(zip(headers, values))
                zipcode = lot["zipcode"]
                if len(zipcode) == 5 and zipcode.isdigit():
                    if key in lots or lot["version"] != "24v2":
                        raise ValueError(f"Unexpected PLUTO match for {key}")
                    lots[key] = lot
    return lots


def label(history, day, price):
    # History is sorted by date. A tuple prefix excludes the whole sale day.
    start = bisect_left(history, (day.replace(year=day.year - 1),))
    end = bisect_left(history, (day,))
    if end - start < 20:
        return None
    return int(price > median(value for _, value in history[start:end]))


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, expected in SOURCES.items():
        if digest(RAW / name) != expected:
            raise ValueError(f"Wrong source version: {name}")
    sales = read_sales()
    lots = read_lots({key for _, _, key, _ in sales})
    history = defaultdict(list)
    records = []
    joined = 0
    for day, number, key, price in sales:
        if key not in lots:
            continue
        lot = lots[key]
        previous = history[lot["zipcode"]]
        if day.year == 2025:
            joined += 1
            target = label(previous, day, price)
            if target is not None:
                records.append([day.isoformat(), number, target, *features(lot, day).values()])
        # Even sales without enough comparisons supply history for later dates.
        previous.append((day, price))

    table = pd.DataFrame(records, columns=["date", "source_row", "label", *FEATURES])
    early = table["date"] < "2025-07-01"
    parts = {"development": table[early], "holdout": table[~early]}
    counts = {"joined": joined, "labelled": len(table)}
    for name, part in parts.items():
        counts[name] = [len(part), int(part.label.sum()), round(100 * part.label.mean(), 1)]
    expected = {"joined": 7908, "labelled": 7894, "development": [3750, 2030, 54.1],
                "holdout": [4144, 2200, 53.1]}
    if counts != expected:
        raise ValueError(f"Counts differ from A3: {counts}")
    report = {"counts": counts, "sources": SOURCES, "sha256": {}}
    for name, part in parts.items():
        path = OUT / f"{name}.csv"
        temp = path.with_suffix(".tmp")
        part.to_csv(temp, index=False, lineterminator="\n")
        report["sha256"][name] = digest(temp)
        temp.replace(path)
    Path("checks.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(counts, report["sha256"])


if __name__ == "__main__":
    build()
