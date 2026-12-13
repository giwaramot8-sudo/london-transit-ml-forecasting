from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
metrics_path = root / "outputs" / "model_metrics.csv"
readme_path = root / "README.md"

metrics = pd.read_csv(metrics_path).sort_values("MAE_minutes")
best = metrics.iloc[0]

table = [
    "| Model | MAE (minutes) | RMSE (minutes) | R² |",
    "|---|---:|---:|---:|",
]
for _, row in metrics.iterrows():
    table.append(
        f"| {row['model']} | {row['MAE_minutes']:.2f} | "
        f"{row['RMSE_minutes']:.2f} | {row['R2']:.3f} |"
    )

section = (
    "## Model execution results\n\n"
    "The modelling notebook was executed against the repository dataset. "
    "The test split holds out complete hub–postcode-district–time-window groups "
    "rather than randomly separating repeated timetable rows.\n\n"
    f"**Best model by MAE:** {best['model']} — "
    f"MAE **{best['MAE_minutes']:.2f} minutes**, "
    f"RMSE **{best['RMSE_minutes']:.2f} minutes**, "
    f"R² **{best['R2']:.3f}**.\n\n"
    + "\n".join(table)
    + "\n\n"
    "Executed notebook: [outputs/02_london_transit_model_analysis_executed.ipynb]"
    "(outputs/02_london_transit_model_analysis_executed.ipynb)  \n"
    "Metrics: [outputs/model_metrics.csv](outputs/model_metrics.csv)  \n"
    "Held-out predictions: [outputs/test_predictions.csv](outputs/test_predictions.csv)  \n"
    "Diagnostic plot: [outputs/actual_vs_predicted.png](outputs/actual_vs_predicted.png)\n\n"
    "_Metrics describe this dataset and group-based holdout split; they are not a guarantee "
    "of live or future timetable accuracy._"
)

start = "<!-- MODEL_RESULTS_START -->"
end = "<!-- MODEL_RESULTS_END -->"
readme = readme_path.read_text(encoding="utf-8")
if start not in readme or end not in readme:
    raise RuntimeError("README model-results markers are missing.")
prefix, rest = readme.split(start, 1)
_, suffix = rest.split(end, 1)
readme_path.write_text(prefix + start + "\n\n" + section + "\n\n" + end + suffix, encoding="utf-8")
