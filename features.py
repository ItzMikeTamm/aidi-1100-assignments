"""Shared PLUTO 24v2 feature definitions. No training or file reads on import."""
from datetime import date
from math import nan

FEATURES = ["zipcode", "bldgclass", "lotarea", "bldgarea", "unitstotal", "age", "area_per_unit"]


def features(lot, sale_date: date):
    year = float(lot["yearbuilt"] or nan)
    area = float(lot["bldgarea"] or nan)
    units = float(lot["unitstotal"] or nan)
    return {
        "zipcode": str(lot["zipcode"]),
        "bldgclass": lot["bldgclass"],
        "lotarea": float(lot["lotarea"] or nan),
        "bldgarea": area,
        "unitstotal": units,
        "age": sale_date.year - year if 0 < year <= sale_date.year else nan,
        "area_per_unit": area / units if units > 0 else nan,
    }
