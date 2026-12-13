# Comparative Analysis of Machine Learning Regression Models for Public Transport Workforce Accessibility to Greater London Logistics Hubs

## Project overview

This research examines scheduled public-transport accessibility from residential postcode districts to five Greater London logistics and industrial employment hubs. The intended regression task is to estimate scheduled journey duration from spatial and timetable characteristics.

The main data-preparation notebook is [01_tfl_data_collection.ipynb](01_tfl_data_collection.ipynb). Its executed version is [outputs/01_tfl_data_collection_executed.ipynb](outputs/01_tfl_data_collection_executed.ipynb).

This project stage covers data collection design, geocoding, distance-feature construction, dataset audit and preparation of target/predictor columns. It does not train regression models.

## Research objectives

1. Define five Greater London logistics and industrial employment hubs.
2. Represent residential workforce geography using 100 postcode districts.
3. Geocode hub and residential outward codes and calculate a circuity-adjusted distance proxy.
4. Query scheduled public-transport journey durations for six daily departure windows.
5. Validate the dataset and prepare a leakage-safe target and predictor matrix.

## Study design

| Element | Scope |
|---|---|
| Employment hubs | Park Royal West, Croydon South, Enfield North, Barking East and Heathrow Cargo |
| Residential sample | 100 postcode districts |
| Timetable dates | 23, 25, 27, 28 and 29 November 2026 |
| Departure windows | 06:30, 08:30, 12:30, 15:30, 17:45 and 22:00 |
| Planned request count | 5,000 |
| Journey direction for final collection | Residential postcode district to employment hub |
| Target | scheduled_transit_mins |

The five dates represent Monday, Wednesday, Friday, Saturday and Sunday. Tuesday and Thursday are not part of the preserved sample design. The postcode list is rotated across hub/window combinations to distribute the planned 5,000 calls.

## Data sources

- **TfL Unified API — Journey Results:** [API documentation](https://push-api-nile.tfl.gov.uk/swagger/ui/index.html). The endpoint accepts an origin, destination, date in YYYYMMDD format, time in HHmm format and a departure/arrival indicator. TfL's [open-data portal](https://tfl.gov.uk/info-for/open-data-users/our-open-data) describes its transport data feeds.
- **TfL API registration:** [Register for an application ID and key](https://api-portal.tfl.gov.uk/signup).
- **Geographic reference:** GB outward-code centroids and locality names via [pgeocode](https://pypi.org/project/pgeocode/).

TfL data use is subject to its applicable open-data terms. The postcode-centroid layer is an approximate geographic representation and does not identify individual workers or home addresses.

## Data collection methodology

The cleaned notebook uses the TfL Unified API route:

https://api.tfl.gov.uk/Journey/JourneyResults/{from}/to/{to}

Requests specify the planned date, departure time, timeIs=Departing and a journey preference. The corrected research direction is residential postcode district to employment hub, matching the workforce-accessibility question.

The earlier re-uploaded notebook constructed URLs using the public website hostname and an incomplete path: it started with https://tfl.gov.uk followed immediately by coordinates and omitted the documented API route. It also used a broad exception handler that silently discarded URL, HTTP, JSON parsing and response-schema errors. As a result, the prior 5,000-call log did not distinguish HTTP failures, malformed responses and genuine no-journey responses. The revised collector uses the documented API route, checks the JSON response structure, applies a slower request interval, retries transient 429/5xx responses, and records failures for display.

## Methodological corrections and limitations

### Historical timetable replay

The original sample period, 23–29 November 2026, is now in the past. The reviewed public TfL Unified API documentation describes journey planning for a supplied date and time but does not guarantee a historical replay archive for reproducing past planner responses. The notebook therefore does not send live requests for the expired date range.

For a reproducible final dataset, use one of these approaches:

1. Select and document a future timetable week, then run the collector with those future dates and TfL credentials; or
2. Obtain a dated archived timetable feed that covers the intended study dates and calculate journeys with a documented routing engine. A versioned GTFS archive may be useful for investigation, but identify the archive provider, feed timestamp and licence. The [Transitland TfL feed page](https://www.transit.land/data/feeds/f-transport~for~london) lists dated feed versions; it is a secondary archive, not an official TfL archive.

### Journey direction

The previous collection code requested hub-to-residential journeys. Workforce accessibility to a hub requires residential-to-hub journeys. The cleaned notebook corrects the request direction for future collection. Existing duration values cannot be reversed after collection, so the existing CSV is retained as a legacy snapshot and is not marked ready for final regression modelling.

### Distance proxy

circuity_adjusted_km is calculated as the Haversine distance between outward-code centroids multiplied by 1.28. It is an approximate circuity-adjusted spatial feature, not an observed road distance or public-transport network distance. The factor should be justified in the methodology chapter and may be tested in sensitivity analysis.

### Existing data provenance

The repository contains a 4,931-row CSV uploaded separately from the failed 12 December notebook run. That failed execution reported 5,000 API calls, zero journeys and a final KeyError; it did not produce the populated root CSV. Request-level logs for the 4,931-row snapshot are not present. The audit below therefore reports structural validation, not proof that each journey was freshly returned by TfL in that failed run.

## Dataset description and audit

The pre-existing repository snapshot was structurally audited by the cleaned notebook:

| Audit item | Result |
|---|---:|
| Records | 4,931 |
| Columns | 14 |
| Missing values | 0 |
| Duplicate journey keys | 0 |
| Hubs represented | 5 |
| Residential postcodes represented | 100 |
| Representative dates | 5 |
| Departure windows | 6 |
| Scheduled duration range | 18–146 minutes |
| Circuity-adjusted distance range | 3.16–59.60 km |

The numeric checks confirm positive, finite values and no missing fields in the CSV. Post-routing fields such as num_transit_legs, transit_modes and active_disruption are not present. The notebook standardises date formatting and renames the legacy origin_outward_code field to hub_outward_code because those stored values correspond to hub postcodes.

**Important:** structural checks do not resolve the legacy journey-direction and data-provenance limitations. The existing snapshot is not marked ready for final model training until a corrected residential-to-hub dataset is collected or reconstructed.

## Target and predictor variables

- **Target:** scheduled_transit_mins
- **Predictors:** circuity_adjusted_km, hub_name, worker_outward_code, time_window, departure_hour, day_of_week and is_weekend.
- **Excluded post-routing variables:** num_transit_legs, transit_modes and active_disruption.

The notebook creates X and y for inspection but does not train or evaluate models.

## Notebook execution instructions

### Local Jupyter

1. Clone the repository and enter its directory.
2. Install dependencies: pip install numpy pandas requests pgeocode nbformat nbclient.
3. Open 01_tfl_data_collection.ipynb and run all cells from top to bottom.
4. The original November 2026 dates are intentionally not queried because they are historical. The notebook audits the existing CSV instead.

### Google Colab

1. Open 01_tfl_data_collection.ipynb in Colab.
2. Run all cells from top to bottom.
3. For a new collection, update QUERY_DATES to a future timetable period and change RUN_LIVE_COLLECTION to True.
4. Add TFL_APP_ID and TFL_APP_KEY to Colab Secrets and grant the notebook access to those secrets, or set them as environment variables in a trusted local environment.
5. Re-run from the first cell. The collector reports HTTP status counts, no-journey responses and request failures. It will not replace the dataset with a partial or failed collection.

Never commit API credentials to the repository.

## GitHub Actions execution

The workflow at .github/workflows/research-notebook.yml executes the notebook when it or the source notebook changes. It saves the executed notebook to outputs/01_tfl_data_collection_executed.ipynb and commits the validated CSV export. A workflow can also be started from the repository Actions tab.

For future live collection through GitHub Actions, add repository secrets named TFL_APP_ID and TFL_APP_KEY under Settings → Secrets and variables → Actions. A live run still requires a future date range and RUN_LIVE_COLLECTION = True in the notebook.

## Reproducibility and academic reporting

Retain the executed notebook, source CSV, collection date/time, date/time parameters, API HTTP status summary, no-journey counts, request failures and the exact timetable/feed version. Report the fixed circuity factor and outward-code centroid limitations. Do not describe a structurally validated legacy snapshot as a newly collected or fully reproducible TfL dataset.

No model training is performed in this repository stage.