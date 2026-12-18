"""Build a clean Queens snapshot from the PLUTO 24v2 archive."""
import argparse
import csv
import io
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

DATABASE = Path("data/derived/queens.sqlite")
ARCHIVE = Path("data/raw/nyc_pluto_24v2_csv.zip")
VERSION = "24v2"
FIELDS = ("borough", "version", "block", "lot", "bbl", "address", "zipcode",
          "bldgclass", "lotarea", "bldgarea", "unitstotal", "yearbuilt")


def normalize(text):
    words = re.sub(r"[.,]", " ", text.upper()).split()
    zipcode = words.pop() if words and re.fullmatch(r"[0-9]{5}", words[-1]) else None
    for suffix in ("NY", "QUEENS"):
        if words and words[-1] == suffix:
            words.pop()
    if words:
        words[-1] = {"ST": "STREET", "AVE": "AVENUE"}.get(words[-1], words[-1])
    return " ".join(words), zipcode


def validate(row):
    if row["version"] != VERSION:
        raise ValueError("expected PLUTO 24v2")
    for field in ("block", "lot", "lotarea", "bldgarea", "unitstotal"):
        if not row[field]:
            raise ValueError(f"missing {field}")
    bbl = re.sub(r"\.0+$", "", row["bbl"])
    block, lot = int(row["block"]), int(row["lot"])
    if (not 1 <= block <= 99999 or not 1 <= lot <= 9999
            or bbl != f"4{block:05d}{lot:04d}"):
        raise ValueError("invalid Queens BBL")
    if not re.fullmatch(r"[0-9]{5}", row["zipcode"]):
        raise ValueError("expected five-digit ZIP")
    street, _ = normalize(row["address"])
    if not street or not row["bldgclass"].strip():
        raise ValueError("missing street or building class")
    areas = []
    for key in ("lotarea", "bldgarea"):
        area = float(row[key])
        if not math.isfinite(area) or area < 0:
            raise ValueError(f"{key} must be finite and nonnegative")
        areas.append(area)
    units = int(row["unitstotal"])
    if units < 0:
        raise ValueError("negative total units")
    year = int(row["yearbuilt"] or 0)
    if not 0 <= year <= 2025:
        raise ValueError("invalid construction year")
    return bbl, street, row["zipcode"], row["bldgclass"], *areas, units, year or None


def import_rows(rows, target=DATABASE):
    target.parent.mkdir(parents=True, exist_ok=True)
    accepted = rejected = 0
    with TemporaryDirectory(dir=target.parent) as folder:
        snapshot = Path(folder) / "lots.sqlite"
        rejects = Path(folder) / "rejects.csv"
        with closing(sqlite3.connect(snapshot)) as db, rejects.open("w", newline="") as log:
            db.execute("""CREATE TABLE lots (
                bbl TEXT PRIMARY KEY, address TEXT NOT NULL, zipcode TEXT NOT NULL,
                bldgclass TEXT NOT NULL, lotarea REAL NOT NULL, bldgarea REAL NOT NULL,
                unitstotal INTEGER NOT NULL, yearbuilt INTEGER) STRICT""")
            db.execute("CREATE TABLE source (version TEXT NOT NULL)")
            db.execute("INSERT INTO source VALUES (?)", (VERSION,))
            writer = csv.writer(log)
            writer.writerow(["source_row", "bbl", "reason"])
            for number, row in rows:
                if row["borough"] != "QN":
                    continue
                try:
                    values = validate(row)
                    db.execute("INSERT INTO lots VALUES (?,?,?,?,?,?,?,?)", values)
                except (ValueError, TypeError, OverflowError, sqlite3.IntegrityError) as error:
                    writer.writerow([number, row["bbl"], str(error)])
                    rejected += 1
                    continue
                accepted += 1
            if not accepted:
                raise ValueError("No valid Queens records. Existing snapshot preserved.")
            db.execute("CREATE INDEX street_zip ON lots(address, zipcode)")
            db.commit()
        rejects.replace(target.with_suffix(".rejects.csv"))
        snapshot.replace(target)
    return accepted, rejected


def source_rows(demo):
    with ZipFile(ARCHIVE) as archive, archive.open("pluto_24v2.csv") as stream:
        reader = csv.reader(io.TextIOWrapper(stream, encoding="latin1"))
        headers = next(reader)
        positions = [headers.index(key) for key in FIELDS]
        for number, values in enumerate(reader, 2):
            if values[positions[0]] != "QN":
                continue
            row = {field: values[pos].strip() if pos < len(values) else ""
                   for field, pos in zip(FIELDS, positions)}
            if demo and row["bbl"].split(".")[0] == "4062030042":
                yield "DEMO", dict(row, block="99999", lot="9999", bbl="4999999999", lotarea="-1")
                demo = False
            yield number, row



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Inject a negative area into the input stream")
    args = parser.parse_args()
    counts = import_rows(source_rows(args.demo))
    print(f"Accepted {counts[0]}, rejected {counts[1]}. See {DATABASE.with_suffix('.rejects.csv')}")
