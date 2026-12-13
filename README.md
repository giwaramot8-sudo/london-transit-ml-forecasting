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

## Model execution results

The modelling notebook was executed against the repository dataset. The test split holds out complete hub–postcode-district–time-window groups rather than randomly separating repeated timetable rows.

**Best model by MAE:** Extra trees — MAE **5.13 minutes**, RMSE **7.04 minutes**, R² **0.883**.

| Model | MAE (minutes) | RMSE (minutes) | R² |
|---|---:|---:|---:|
| Extra trees | 5.13 | 7.04 | 0.883 |
| HistGradientBoosting | 5.53 | 7.06 | 0.882 |
| Random forest | 5.56 | 7.57 | 0.865 |
| Ridge regression | 6.98 | 9.00 | 0.809 |
| Linear regression | 7.01 | 9.06 | 0.806 |
| Mean baseline | 16.89 | 20.58 | -0.000 |

Executed notebook: [outputs/02_london_transit_model_analysis_executed.ipynb](outputs/02_london_transit_model_analysis_executed.ipynb)  
Metrics: [outputs/model_metrics.csv](outputs/model_metrics.csv)  
Held-out predictions: [outputs/test_predictions.csv](outputs/test_predictions.csv)  
Diagnostic plot: [outputs/actual_vs_predicted.png](outputs/actual_vs_predicted.png)

_Metrics describe this dataset and group-based holdout split; they are not a guarantee of live or future timetable accuracy._

<!-- MODEL_RESULTS_END -->

## Running the analysis

Open the modelling notebook in Google Colab using the link above and select **Runtime → Run all**. The notebook downloads the published CSV from this repository and saves its outputs in an `outputs/` folder.

The repository's automated execution workflow also runs the notebook and commits its output files to `outputs/` after a successful run.
