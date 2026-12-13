#!/usr/bin/env python3
"""Convert the original 22 November 2026 TfL CSV into the cleaned research CSV."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import pgeocode

CIRCUITY_FACTOR = 1.28
EXPECTED_ROWS = 4931


def outward(postcode):
    return str(postcode).strip().upper().split()[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("real_uk_transit_dataset_COMPLETE.csv"))
    parser.add_argument("--output", type=Path, default=Path("london_hub_accessibility_dataset.csv"))
    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(
            f"Original extraction not found: {args.input}. "
            "Place real_uk_transit_dataset_COMPLETE.csv in the repository root or pass --input."
        )

    raw = pd.read_csv(args.input)
    required = [
        "query_date", "day_of_week", "is_weekend", "dispatch_slot",
        "dispatch_hour", "origin_hub_id", "origin_hub_name", "origin_postcode",
        "destination_postcode", "destination_district", "actual_transit_mins",
    ]
    missing = sorted(set(required) - set(raw.columns))
    if missing:
        raise ValueError(f"Original extraction is missing columns: {missing}")
    if len(raw) != EXPECTED_ROWS:
        raise ValueError(f"Expected {EXPECTED_ROWS:,} original records; found {len(raw):,}.")

    # Recreate the outward-code centroid distance used in the original
    # post-processing cell: Haversine distance multiplied by 1.28.
    nomi = pgeocode.Nominatim("gb")
    all_postcodes = pd.concat([raw["origin_postcode"], raw["destination_postcode"]])
    coordinates = {}
    for code in sorted({outward(pc) for pc in all_postcodes}):
        point = nomi.query_postal_code(code)
        if pd.isna(point.latitude) or pd.isna(point.longitude):
            raise ValueError(f"Could not geocode outward code: {code}")
        coordinates[code] = (float(point.latitude), float(point.longitude))

    origin_codes = raw["origin_postcode"].map(outward)
    worker_codes = raw["destination_postcode"].map(outward)
    lat1 = np.radians(origin_codes.map(lambda code: coordinates[code][0]).to_numpy())
    lon1 = np.radians(origin_codes.map(lambda code: coordinates[code][1]).to_numpy())
    lat2 = np.radians(worker_codes.map(lambda code: coordinates[code][0]).to_numpy())
    lon2 = np.radians(worker_codes.map(lambda code: coordinates[code][1]).to_numpy())

    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    straight_km = 2 * 6371.0 * np.arcsin(np.sqrt(a))
    distance_km = np.round(straight_km * CIRCUITY_FACTOR, 2)

    dates = pd.to_datetime(raw["query_date"], errors="coerce")
    duration = pd.to_numeric(raw["actual_transit_mins"], errors="coerce")
    if dates.isna().any() or duration.isna().any() or (duration <= 0).any():
        raise ValueError("Invalid extraction dates or TfL planned journey-time estimates.")
    if not np.isclose(duration, np.round(duration)).all():
        raise ValueError("The original TfL duration values are expected to be whole minutes.")
    duration = duration.astype(int)

    # Explicit selection drops OSRM/free-flow and post-routing fields.
    cleaned = pd.DataFrame({
        "schedule_date": dates.dt.strftime("%Y-%m-%d"),
        "day_of_week": raw["day_of_week"],
        "is_weekend": pd.to_numeric(raw["is_weekend"], errors="raise").astype(int),
        "time_window": raw["dispatch_slot"],
        "departure_hour": pd.to_numeric(raw["dispatch_hour"], errors="raise").astype(int),
        "hub_id": raw["origin_hub_id"],
        "hub_name": raw["origin_hub_name"],
        "hub_postcode": raw["origin_postcode"],
        "hub_outward_code": origin_codes,
        "worker_postcode": raw["destination_postcode"],
        "worker_outward_code": worker_codes,
        "worker_district": raw["destination_district"],
        "circuity_adjusted_km": distance_km,
        "scheduled_transit_mins": duration,
    })

    if cleaned["hub_id"].nunique() != 5 or cleaned["worker_postcode"].nunique() != 100:
        raise ValueError("The source does not contain the expected five hubs and 100 postcodes.")
    if cleaned["schedule_date"].nunique() != 5 or cleaned["time_window"].nunique() != 6:
        raise ValueError("The source does not contain the expected five dates and six time windows.")
    if cleaned.isna().any().any():
        raise ValueError("Missing values remain in the cleaned dataset.")
    keys = ["schedule_date", "time_window", "hub_id", "worker_postcode"]
    if cleaned.duplicated(keys).any():
        raise ValueError("Duplicate journey keys found.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    print(f"Transformed {len(raw):,} source records into {len(cleaned):,} cleaned records.")
    print(f"Output columns: {len(cleaned.columns)}")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
