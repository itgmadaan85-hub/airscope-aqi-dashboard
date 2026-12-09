# Air Quality Analysis – AQI Dashboard

A Python + Streamlit dashboard for exploring daily Air Quality Index (AQI) data.

## Project files

- `airscope_app.py` – Streamlit dashboard application.
- `india-in-data-ghaziabad-daily-aqi.csv` – daily AQI dataset loaded by default.
- `AirScope_Ghaziabad_AQI_Data_Nov_Dec_2026.xlsx` – companion workbook for reviewing the dataset and its source notes.
- `requirements.txt` – pinned Python dependencies.

## Dashboard features

- AQI overview with summary metrics and a latest-reading gauge.
- Daily trend with optional exponential moving average (EMA).
- Daily scatter and pattern analysis.
- AQI category analysis.
- Calendar heatmap.
- Location comparison using additional CSV or Excel files.
- Filterable data explorer with CSV export.

The dashboard uses daily AQI values. It does not generate hourly observations or pollutant concentration series.

## Update the existing GitHub deployment

1. Extract this ZIP file.
2. Open the existing GitHub repository `itgmadaan85-hub/airscope-aqi-dashboard`.
3. Replace `airscope_app.py`, `requirements.txt`, and `india-in-data-ghaziabad-daily-aqi.csv` with the files from this package. Keep the same filenames.
4. Commit the changes to the `main` branch.
5. Streamlit Community Cloud will detect the commit and redeploy the existing app. Check **Manage app → Logs** if deployment does not complete.

Keep the app's main file path as `airscope_app.py`. The Streamlit Cloud Python version should be set to **3.12** for the pinned dependencies in this package.

## Run locally on Windows

```bash
py -m pip install -r requirements.txt
py -m streamlit run airscope_app.py
```

## Input file format

Uploaded CSV or Excel files must contain at least `date` and `AQI` columns. Column names are case-insensitive. If dates omit the year, use the year selector in the sidebar.
