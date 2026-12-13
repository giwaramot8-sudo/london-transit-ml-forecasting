# Comparative Analysis of ML Regression Models for Public Transport Workforce Accessibility to Greater London Logistics Hubs

## Dataset Overview (`london_hub_accessibility_dataset.csv`)

* **Records:** 4,931 scheduled point-to-point public transport journey estimates across Greater London.
* **Sources:** Transport for London (TfL) Unified Journey API (UK Open Government Licence) and GeoNames outward-code (postcode district) centroids via `pgeocode`.
* **Scope:** 5 major Greater London logistics and industrial hubs (`Park_Royal_West`, `Croydon_South`, `Enfield_North`, `Barking_East`, `Heathrow_Cargo`), 100 residential postcode districts, and 6 daily shift-commute windows across 5 representative timetable days (queried 22 November 2026 for schedules spanning 23–29 November 2026).
* **Features & Target:** Exogenous pre-routing spatial and temporal predictors (`circuity_adjusted_km`, `hub_name`, `worker_outward_code`, `time_window`, `departure_hour`, `day_of_week`, `is_weekend`) predicting `scheduled_transit_mins`.

## Notebook

* [01_tfl_data_collection.ipynb](01_tfl_data_collection.ipynb) contains the full TfL journey-data collection notebook.

## Notebook execution

<!-- NOTEBOOK_EXECUTION_START -->
The original notebook was executed from its first cell to its last on **12 December 2026**. Its TfL loop completed 5,000 requests for the notebook's hardcoded 23–29 November 2026 timetable dates and returned **0 journey records**. The final export cell raised a KeyError because the results table was empty, so no populated dataset was produced. The executed notebook below preserves the cell outputs and error.

- Executed notebook: [outputs/01_tfl_data_collection_executed.ipynb](outputs/01_tfl_data_collection_executed.ipynb)
- Generated CSV: [outputs/run/london_hub_accessibility_dataset.csv](outputs/run/london_hub_accessibility_dataset.csv) (empty; 0 records).
<!-- NOTEBOOK_EXECUTION_END -->
