# Comparative Analysis of ML Regression Models for Public Transport Workforce Accessibility to Greater London Logistics Hubs

## Dataset Overview (`london_hub_accessibility_dataset.csv`)

* **Records:** 4,931 scheduled point-to-point public transport journey estimates across Greater London.
* **Sources:** Transport for London (TfL) Unified Journey API (UK Open Government Licence) and GeoNames outward-code (postcode district) centroids via `pgeocode`.
* **Scope:** 5 major Greater London logistics and industrial hubs (`Park_Royal_West`, `Croydon_South`, `Enfield_North`, `Barking_East`, `Heathrow_Cargo`), 100 residential postcode districts, and 6 daily shift-commute windows across 5 representative timetable days (queried 22 November 2026 for schedules spanning 23–29 November 2026).
* **Features & Target:** Exogenous pre-routing spatial and temporal predictors (`circuity_adjusted_km`, `hub_name`, `worker_outward_code`, `time_window`, `departure_hour`, `day_of_week`, `is_weekend`) predicting `scheduled_transit_mins` with zero target leakage or collinear derivations.
