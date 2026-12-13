# Comparative Analysis of ML Regression Models for Public Transport Workforce Accessibility to Greater London Logistics Hubs

## Dataset Overview (`london_hub_accessibility_dataset.csv`)

* **Records:** 4,931 scheduled point-to-point public transport journey estimates across Greater London.
* **Sources:** Transport for London (TfL) Unified Journey API (UK Open Government Licence) and GeoNames outward-code (postcode district) centroids via `pgeocode`.
* **Scope:** 5 major Greater London logistics and industrial hubs (`Park_Royal_West`, `Croydon_South`, `Enfield_North`, `Barking_East`, `Heathrow_Cargo`), 100 residential postcode districts, and 6 daily shift-commute windows across 5 representative timetable days (queried 22 November 2026 for schedules spanning 23–29 November 2026).
* **Features & Target:** Exogenous pre-routing spatial and temporal predictors (`circuity_adjusted_km`, `hub_name`, `worker_outward_code`, `time_window`, `departure_hour`, `day_of_week`, `is_weekend`) predicting `scheduled_transit_mins`.

## Notebooks

* [01_tfl_data_collection.ipynb](01_tfl_data_collection.ipynb) contains the TfL journey-data collection process.
* [02_london_transit_model_analysis.ipynb](notebooks/02_london_transit_model_analysis.ipynb) compares a mean baseline, linear and ridge regression, random forest, extra trees, and histogram gradient boosting models. It is also ready to open in [Google Colab](https://colab.research.google.com/github/giwaramot8-sudo/london-transit-ml-forecasting/blob/main/notebooks/02_london_transit_model_analysis.ipynb).

## Model execution results

<!-- MODEL_RESULTS_START -->

The modelling notebook is ready to execute. GitHub Actions runs it on updates to the notebook, model script, or dataset, then commits the executed notebook, metrics, predictions, diagnostic plot, and measured results below.

<!-- MODEL_RESULTS_END -->

## Running the analysis

Open the modelling notebook in Google Colab using the link above and select **Runtime → Run all**. The notebook downloads the published CSV from this repository and saves its outputs in an `outputs/` folder.

The repository's automated execution workflow also runs the notebook and commits its output files to `outputs/` after a successful run.
