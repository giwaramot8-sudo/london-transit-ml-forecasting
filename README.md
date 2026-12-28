# A Comparative Machine Learning Study of Planned Public Transport Journey Times from Greater London Logistics Hubs to Residential Areas

## Project overview

This study examines TfL journey-planner time estimates for journeys recorded from five Greater London logistics and industrial hubs to residential postcode districts. The current preserved dataset contains 4,931 records across five hubs and 100 residential postcode districts. The regression target is `scheduled_transit_mins`.

The project examines potential public transport accessibility between logistics employment locations and residential postcode areas. It compares models for estimating TfL planned journey times. The dataset does not identify actual employees, their home addresses or their commuting behaviour, and it does not measure completed passenger journeys.

The repository contains four notebooks:

1. [00_original_tfl_collection.ipynb](00_original_tfl_collection.ipynb): the original notebook that collected the journey times from TfL. It is kept as a record and should not be run again.
2. [01_tfl_data_collection.ipynb](01_tfl_data_collection.ipynb): checks the saved data. Its executed version is [outputs/01_tfl_data_collection_executed.ipynb](outputs/01_tfl_data_collection_executed.ipynb).
3. [02_model_comparison.ipynb](02_model_comparison.ipynb): compares the four models and contains the results.
4. [03_further_checks.ipynb](03_further_checks.ipynb): runs the further checks reported in Chapter 4 and Appendix C. It uses cv_folds.csv.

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

- **Transport for London (TfL) Unified API — Journey Results:** [API documentation](https://api.tfl.gov.uk).
- **Geographic reference:** GB postcode outward-code centroids accessed through [pgeocode](https://pypi.org/project/pgeocode/), using its GeoNames-based geographic reference data. These are approximate outward-code-level locations, not ONS Postcode Directory coordinates or individual residential addresses.

Journeys were requested between the centre points of postcode districts, not from the exact hub addresses. Journey times may therefore differ from those starting at the actual sites. Three hub–district pairs (Park Royal–NW10, Croydon–CR0 and Barking–IG11) had the same start and end point, which probably explains 30 of the 69 missing journeys.

The original extraction was run on **21 November 2026** for prospective timetable dates from 23 to 29 November 2026. It queried five hubs, 100 residential postcode districts and six departure windows. The study design specifies 5,000 requests (see the design check in notebook 01); the saved extraction contains 4,931 journey records. The five dates are intended journey dates supplied to the planner; they are not dates on which completed passenger journeys were observed.

The preserved journey durations were taken from the TfL Journey Planner response. The raw extraction records each logistics hub as the origin and each residential postcode as the destination. The original field `actual_transit_mins` was renamed `scheduled_transit_mins` in the cleaned dataset to describe its meaning more accurately; the rename does not change the values. The durations are planner estimates, not observed passenger journey outcomes.

## Rebuilding the cleaned dataset from the original extraction

The repository CSV is the cleaned version of the original 4,931-row extraction. It is not a fresh API pull. The original extraction is committed in the repository root as `real_uk_transit_dataset_COMPLETE.csv`. The subsequent Colab processing calculated the outward-code distance proxy; the preparation script documents the transformation into the cleaned dataset.

The transformation is now captured in [`scripts/prepare_tfl_dataset.py`](scripts/prepare_tfl_dataset.py). It:

1. Reads the original extraction columns (`query_date`, `dispatch_slot`, `origin_hub_id`, `origin_postcode`, `destination_postcode` and `actual_transit_mins`).
2. Renames these to the research schema, including `scheduled_transit_mins` for the TfL journey-planner duration.
3. Calculates `circuity_adjusted_km` from GeoNames outward-code centroids using the Haversine formula and the 1.28 circuity factor.
4. Excludes `freeflow_drive_mins`, `num_transit_legs`, `transit_modes` and `active_disruption` from the cleaned modelling table.
5. Checks the 4,931-row count, five hubs, 100 destination postcodes, five timetable dates, six departure windows and duplicate journey keys before writing the cleaned CSV.

Run it from the repository root:

```bash
pip install -r requirements.txt
python scripts/prepare_tfl_dataset.py
```

**Source-file note:** The original file from the 21 November 2026 Colab extraction is committed in the repository root as `real_uk_transit_dataset_COMPLETE.csv`. The default script command reads this file and generates `london_hub_accessibility_dataset.csv`. The script does not make new TfL API requests or fabricate or alter journey durations.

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

The output contains `circuity_adjusted_km` and `scheduled_transit_mins`. The distance feature is an outward-code centroid distance proxy, not a measured road or public-transport network distance. The 100 residential postcode locations are geographic sample points, not verified employee home addresses. The study therefore discusses potential workforce accessibility rather than actual employee commuting or freight accessibility.

## Target and predictor variables

- **Target:** `scheduled_transit_mins`
- **Core predictors:** `circuity_adjusted_km`, `hub_name`, `worker_outward_code`, `time_window` and `day_of_week`.
- **Retained for descriptive checks, not used in the core predictor set:** `departure_hour` (represented by `time_window`) and `is_weekend` (derivable from `day_of_week`).
- **Excluded from the cleaned modelling table:** `freeflow_drive_mins`, `num_transit_legs`, `transit_modes` and `active_disruption`.

No regression models are trained in the data-preparation notebook.

## Historical timetable limitation

The November 2026 timetable dates are now in the past. The live TfL Journey Planner API is not treated as a way to reproduce the original historical pull. The cleaned dataset therefore remains based on the saved 21 November extraction, and the transformation script makes that processing reproducible when the original CSV is available.

The original extraction code is kept in [`00_original_tfl_collection.ipynb`](00_original_tfl_collection.ipynb). Its saved output shows 5,000 requests and 4,931 saved journeys. It did not record a reason for each of the 69 requests without a journey, and the TfL timetable version was not saved; both are limitations of the data.

**OSRM note:** the original notebook tried to get road distances from OSRM, but no OSRM values were used. `road_distance_km` and `freeflow_drive_mins` in the raw file were calculated afterwards from the Haversine distance multiplied by 1.28, and a fixed speed of 28 km/h.

## Notebook execution

### Local Jupyter

1. Clone the repository.
2. Install notebook dependencies: `pip install -r requirements.txt`.
3. Open `01_tfl_data_collection.ipynb` and run all cells from top to bottom.

### Google Colab

1. Open `01_tfl_data_collection.ipynb` in Colab.
2. Run all cells from top to bottom.
3. The original November timetable dates are not queried again. The notebook audits the saved cleaned CSV.

The executed notebook is committed at [`outputs/01_tfl_data_collection_executed.ipynb`](outputs/01_tfl_data_collection_executed.ipynb). It runs from top to bottom without errors, verifies the cleaned dataset against the original extraction row by row, and reports: READY FOR MODELLING. The model comparison follows in `02_model_comparison.ipynb`.

## How the executed notebook was produced

`outputs/01_tfl_data_collection_executed.ipynb` was generated automatically by
the GitHub Actions workflow `.github/workflows/research-notebook.yml`. The
workflow runs `01_tfl_data_collection.ipynb` from top to bottom with nbclient on
Python 3.11 and commits the output under the repository owner's name. The latest
run was on 28 December 2026. It made no new TfL requests: it audits the saved
21 November 2026 extraction.
