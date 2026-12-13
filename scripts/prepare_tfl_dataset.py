#!/usr/bin/env python3
"""Transform the 22 November 2026 TfL extraction into the research CSV.

Input: real_uk_transit_dataset.csv (the file downloaded by the original
TfL extraction notebook after its 5,000-request run).

Output: london_hub_accessibility_dataset.csv

The script preserves the 4,931 extracted journey durations, renames the
research fields, recalculates the outward-code Haversine distance using
the original 1.28 circuity factor, and excludes OSRM/free-flow and
post-routing fields.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import pgeocode


EXPECTED_RECORDS = 4_931
CIRCUITY_FACTOR = 1.28

HUB_POSTCODES = {
    "HUB_PARK_ROYAL": "NW10 7NY",
    "HUB_CROYDON": "CR0 4WQ",
    "HUB_ENFIELD": "EN3 7PZ",
    "HUB_BARKING": "IG11 0AD",
    "HUB_HEATHROW": "TW6 2GW",
}

EXPECTED_OUTPUT_COLUMNS = [
    "schedule_date",
    "day_of_week",
    "is_weekend",
    "time_window",
    "departure_hour",
    "hub_id",
    "hub_name",
    "hub_postcode",
    "hub_outward_code",
    "worker_postcode",
    "worker_outward_code",
    "worker_district",
    "circuity_adjusted_km",
    "scheduled_transit_mins",
]

REQUIRED_SOURCE_COLUMNS = [
    "query_date",
    "day_of_week",
    "is_weekend",
    "dispatch_slot",
    "dispatch_hour",
    "origin_hub_id",
    "origin_hub_name",
    "origin_postcode",
    "destination_postcode",
    "destination_district",
    "actual_transit_mins",
]


def outward_code(postcode: object) -> str:
    """Return the outward-code (postcode district) component."""
    value = str(postcode).strip().upper()
    if not value or value.lower() == "nan":
        raise ValueError("A blank postcode was found in the source extraction.")
    return value.split()[0]


def parse_query_dates(values: pd.Series) -> pd.Series:
    """Parse dates in the original extraction's ISO format."""
    parsed = pd.to_datetime(values, errors="coerce", format="%Y-%m-%d")
    unresolved = parsed.isna()
    if unresolved.any():
        parsed.loc[unresolved] = pd.to_datetime(
            values.loc[unresolved], errors="coerce", format="%Y%m%d"
        )
    if parsed.isna().any():
        examples = values.loc[parsed.isna()].head(5).tolist()
        raise ValueError(f"Unrecognised query_date values, examples: {examples}")
    return parsed


def build_centroid_lookup(postcodes: pd.Series) -> dict[str, tuple[float, float]]:
    """Geocode each unique outward code using pgeocode's GB dataset."""
    geocoder = pgeocode.Nominatim("gb")
    lookup: dict[str, tuple[float, float]] = {}
    outward_codes = sorted({outward_code(value) for value in postcodes})

    for outward in outward_codes:
        result = geocoder.query_postal_code(outward)
        latitude = getattr(result, "latitude", np.nan)
        longitude = getattr(result, "longitude", np.nan)
        if pd.isna(latitude) or pd.isna(longitude):
            raise ValueError(f"Could not geocode outward code: {outward}")
        lookup[outward] = (float(latitude), float(longitude))

    return lookup


def haversine_circuity_km(
    lat1: np.ndarray,
    lon1: np.ndarray,
    lat2: np.ndarray,
    lon2: np.ndarray,
) -> np.ndarray:
    """Compute centroid Haversine distance multiplied by the 1.28 factor."""
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    a = (
        np.sin(delta_lat / 2.0) ** 2
        + np.cos(lat1_rad)
        * np.cos(lat2_rad)
        * np.sin(delta_lon / 2.0) ** 2
    )
    straight_line_km = 2.0 * 6371.0 * np.arcsin(np.sqrt(a))
    return np.round(straight_line_km * CIRCUITY_FACTOR, 2)


def transform_extraction(source: pd.DataFrame) -> pd.DataFrame:
    """Transform the original extraction columns into the research schema."""
    missing = sorted(set(REQUIRED_SOURCE_COLUMNS) - set(source.columns))
    if missing:
        raise ValueError(f"Original extraction is missing columns: {missing}")

    if len(source) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS:,} rows from the 22 November extraction; "
            f"received {len(source):,}."
        )

    raw = source.copy()

    # Validate the five hub identifiers and their source postcodes.
    observed_hubs = set(raw["origin_hub_id"].dropna().astype(str))
    if observed_hubs != set(HUB_POSTCODES):
        raise ValueError(
            "The source extraction does not contain exactly the five configured "
            f"hub IDs. Found: {sorted(observed_hubs)}"
        )

    hub_postcode_by_id = raw.groupby("origin_hub_id")["origin_postcode"].agg(
        lambda values: set(values.dropna().astype(str))
    )
    for hub_id, expected_postcode in HUB_POSTCODES.items():
        if hub_postcode_by_id.get(hub_id) != {expected_postcode}:
            raise ValueError(
                f"Unexpected origin_postcode for {hub_id}: "
                f"{hub_postcode_by_id.get(hub_id)}"
            )

    dates = parse_query_dates(raw["query_date"])
    origin_codes = raw["origin_postcode"].map(outward_code)
    worker_codes = raw["destination_postcode"].map(outward_code)

    centroids = build_centroid_lookup(
        pd.concat([raw["origin_postcode"], raw["destination_postcode"]], ignore_index=True)
    )

    origin_lat = np.array([centroids[code][0] for code in origin_codes])
    origin_lon = np.array([centroids[code][1] for code in origin_codes])
    worker_lat = np.array([centroids[code][0] for code in worker_codes])
    worker_lon = np.array([centroids[code][1] for code in worker_codes])

    distance = haversine_circuity_km(
        origin_lat, origin_lon, worker_lat, worker_lon
    )

    duration = pd.to_numeric(raw["actual_transit_mins"], errors="coerce")
    if duration.isna().any() or (duration <= 0).any():
        raise ValueError("The source contains missing, non-numeric or non-positive journey durations.")

    cleaned = pd.DataFrame(
        {
            "schedule_date": dates.dt.strftime("%Y-%m-%d"),
            "day_of_week": raw["day_of_week"].astype(str),
            "is_weekend": pd.to_numeric(raw["is_weekend"], errors="raise").astype(int),
            "time_window": raw["dispatch_slot"].astype(str),
            "departure_hour": pd.to_numeric(raw["dispatch_hour"], errors="raise").astype(int),
            "hub_id": raw["origin_hub_id"].astype(str),
            "hub_name": raw["origin_hub_name"].astype(str),
            "hub_postcode": raw["origin_postcode"].astype(str),
            "hub_outward_code": origin_codes,
            "worker_postcode": raw["destination_postcode"].astype(str),
            "worker_outward_code": worker_codes,
            "worker_district": raw["destination_district"].astype(str),
            "circuity_adjusted_km": distance,
            # The extraction stores TfL Journey Planner durations in this field.
            "scheduled_transit_mins": duration,
        }
    )

    cleaned = cleaned[EXPECTED_OUTPUT_COLUMNS]

    # Check the timetable/date and 100-district sample represented in the pull.
    if cleaned["worker_postcode"].nunique() != 100:
        raise ValueError(
            "Expected 100 distinct destination postcodes; found "
            f"{cleaned['worker_postcode'].nunique()}."
        )
    if cleaned["schedule_date"].nunique() != 5:
        raise ValueError("Expected five representative timetable dates.")
    if cleaned["time_window"].nunique() != 6:
        raise ValueError("Expected six departure windows.")
    if cleaned["hub_id"].nunique() != 5:
        raise ValueError("Expected five logistics hubs.")

    key_columns = ["schedule_date", "time_window", "hub_id", "worker_postcode"]
    duplicate_count = int(cleaned.duplicated(subset=key_columns).sum())
    if duplicate_count:
        raise ValueError(f"Found {duplicate_count} duplicate journey keys.")

    if cleaned.isna().any().any():
        missing_counts = cleaned.isna().sum()
        raise ValueError(
            "Missing values remain after transformation:\n"
            + missing_counts[missing_counts > 0].to_string()
        )
    if not np.isfinite(cleaned["circuity_adjusted_km"]).all():
        raise ValueError("Non-finite circuity-adjusted distances were produced.")
    if (cleaned["circuity_adjusted_km"] <= 0).any():
        raise ValueError("Non-positive circuity-adjusted distances were produced.")

    return cleaned


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare the 4,931-row TfL extraction for the research project."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("real_uk_transit_dataset.csv"),
        help="Original CSV downloaded by the 22 November 2026 extraction notebook.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("london_hub_accessibility_dataset.csv"),
        help="Destination cleaned research CSV.",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(
            f"Original extraction not found: {args.input}\n"
            "Place real_uk_transit_dataset.csv in the repository root or pass "
            "its location using --input."
        )

    original = pd.read_csv(args.input)
    cleaned = transform_extraction(original)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)

    print("Original TfL extraction transformed successfully.")
    print(f"Source rows: {len(original):,}")
    print(f"Output rows: {len(cleaned):,}")
    print(f"Output columns: {len(cleaned.columns)}")
    print(f"Distance range: {cleaned['circuity_adjusted_km'].min():.2f}–{cleaned['circuity_adjusted_km'].max():.2f} km")
    print(f"Scheduled duration range: {cleaned['scheduled_transit_mins'].min():.0f}–{cleaned['scheduled_transit_mins'].max():.0f} minutes")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
