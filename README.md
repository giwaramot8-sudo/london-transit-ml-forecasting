# Predicting Public Transport Journey Times Between Greater London Logistics Hubs and Residential Areas: A Comparative Machine Learning Study

## Project overview

This study examines TfL journey-planner time estimates for journeys recorded from five Greater London logistics and industrial hubs to residential postcode districts. The current preserved dataset contains 4,931 records across five hubs and 100 residential postcode districts. The regression target is `scheduled_transit_mins`.

The project focuses on analysing and predicting the recorded hub-to-residential journey times. These are journey-planner estimates, not observed passenger journey outcomes.

The main notebook is [01_tfl_data_collection.ipynb](01_tfl_data_collection.ipynb). Its executed version is [outputs/01_tfl_data_collection_executed.ipynb](outputs/01_tfl_data_collection_executed.ipynb).

## Research scope

| Element | Scope |
|---|---|
| Employment hubs | Park Royal West, Croydon South, Enfield North, Barking East and Heathrow Cargo |
| Residential sample | 100 postcode districts |
| Timetable dates | 23, 25, 27, 28 and 29 November 2026 |
| Departure windows | 06:30, 08:30, 12:30, 15:30, 17:45 and 22:00 |
| Original extraction requests | 5,000 |
| Extracted journey records | 4,931 |
| Journey direction in the preserved dataset | Logistics hub to residential postcode district |
| Target | `scheduled_transit_mins` |

The five timetable dates represent Monday, Wednesday, Friday, Saturday and Sunday. Tuesday and Thursday are not part of the preserved sample.

## Data sources and methodology

- **Transport for London (TfL) Unified API — Journey Results:** [API documentation](https://push-api-nile.tfl.gov.uk/swagger/ui/index.html).
- **Geographic reference:** GB postcode outward-code centroids via [pgeocode](https://pypi.org/project/pgeocode/).

The original extraction was run on **22 November 2026** for prospective timetable dates from 23 to 29 November 2026. It queried five hubs, 100 residential postcode districts and six departure windows. The original notebook output records 5,000 requests and 4,931 returned journey records.

The preserved journey durations were taken from the TfL Journey Planner response. The raw extraction records each logistics hub as the origin and each residential postcode as the destination. These are journey-planner estimates, not observed passenger journey outcomes.

## Rebuilding the cleaned dataset from the original extraction

The repository CSV is the cleaned version of the original 4,931-row extraction. It is not a fresh API pull. The original extraction used the file name `real_uk_transit_dataset.csv`; the subsequent manual Colab processing calculated the outward-code distance proxy and saved a completed intermediate file.

The transformation is now captured in [`scripts/prepare_tfl_dataset.py`](scripts/prepare_tfl_dataset.py). It:

1. Reads the original extraction columns (`query_date`, `dispatch_slot`, `origin_hub_id`, `origin_postcode`, `destination_postcode` and `actual_transit_mins`).
2. Renames these to the research schema, including `scheduled_transit_mins` for the TfL journey-planner duration.
3. Calculates `circuity_adjusted_km` from GeoNames outward-code centroids using the Haversine formula and the 1.28 circuity factor.
4. Excludes `freeflow_drive_mins`, `num_transit_legs`, `transit_modes` and `active_disruption`.
5. Checks the 4,931-row count, five hubs, 100 destination postcodes, five timetable dates, six departure windows and duplicate journey keys before writing the cleaned CSV.

Run it from the repository root:

```bash
pip install pandas numpy pgeocode
python scripts/prepare_tfl_dataset.py --input real_uk_transit_dataset_COMPLETE.csv --output london_hub_accessibility_dataset.csv
```

**Source-file note:** The original file from the 22 November 2026 Colab extraction is now committed in the repository root as `real_uk_transit_dataset_COMPLETE.csv`. The transformation command above uses this original file to generate `london_hub_accessibility_dataset.csv`. The script does not make new TfL API requests and does not fabricate or alter journey durations.

## Dataset description and validation

The committed cleaned dataset contains:

| Check | Result |
|---|---:|
| Records | 4,931 |
| Columns | 14 |
| Missing values | 0 |
| Duplicate journey keys | 0 |
| Hubs represented | 5 |
| Residential postcodes represented | 100 |
| Timetable dates represented | 5 |
| Departure windows represented | 6 |
| Scheduled duration range | 18–146 minutes |
| Circuity-adjusted distance range | 3.16–59.60 km |

The output contains `circuity_adjusted_km` and `scheduled_transit_mins`. The distance feature is an outward-code centroid distance proxy, not a measured road or public-transport network distance.

## Target and predictor variables

- **Target:** `scheduled_transit_mins`
- **Predictors:** `circuity_adjusted_km`, `hub_name`, `worker_outward_code`, `time_window`, `departure_hour`, `day_of_week` and `is_weekend`.
- **Excluded:** `freeflow_drive_mins`, `num_transit_legs`, `transit_modes` and `active_disruption`.

No regression models are trained in the data-preparation notebook.

## Historical timetable limitation

The November 2026 timetable dates are now in the past. The live TfL Journey Planner API is not treated as a way to reproduce the original historical pull. The cleaned dataset therefore remains based on the saved 22 November extraction, and the transformation script makes that processing reproducible when the original CSV is available.

## Notebook execution

### Local Jupyter

1. Clone the repository.
2. Install notebook dependencies: `pip install numpy pandas requests pgeocode nbformat nbclient`.
3. Open `01_tfl_data_collection.ipynb` and run all cells from top to bottom.

### Google Colab

1. Open `01_tfl_data_collection.ipynb` in Colab.
2. Run all cells from top to bottom.
3. The original November timetable dates are not queried again. The notebook audits the saved cleaned CSV.

The executed notebook with saved outputs and execution counts is committed at [`outputs/01_tfl_data_collection_executed.ipynb`](outputs/01_tfl_data_collection_executed.ipynb).

