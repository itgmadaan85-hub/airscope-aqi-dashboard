# AirScope – Interactive AQI Analytics Dashboard

A Python + Streamlit dashboard for exploring daily Air Quality Index (AQI) data. It is prepared for deployment on **Streamlit Community Cloud** and can also be run on a Windows computer.

## What's included

- `airscope_app.py` – Streamlit application (Python backend and interactive interface)
- `india-in-data-ghaziabad-daily-aqi.csv` – supplied Ghaziabad daily AQI dataset used as the default example
- `requirements.txt` – Python packages and pinned versions

## Important data note

The included CSV contains **90 daily observations**, from 15 August to 12 November 2026. It is the earlier supplied dataset, not the later 100-observation combined dataset. The dashboard calculates statistics from the actual file and does not invent missing observations.

The included data contains daily AQI only. It does not contain hourly readings or individual pollutant concentrations (PM2.5, PM10, NO2, SO2, CO, O3), so the app does not fabricate those values. The Location Comparison page accepts additional student/location CSV or Excel files with `date` and `AQI` columns.

## A. Deploy online (recommended): Streamlit Community Cloud

### 1. Create a GitHub repository

1. Sign in to https://github.com/ (create a free account if needed).
2. Click **New** to create a repository.
3. Name it `airscope-aqi-dashboard`.
4. Choose **Public** (simplest for the free Streamlit deployment flow).
5. Click **Create repository**.

### 2. Upload the project files

1. Extract this ZIP file on your computer.
2. In the new GitHub repository, choose **Add file → Upload files**.
3. Upload these three files from the extracted folder: `airscope_app.py`, `requirements.txt`, and `india-in-data-ghaziabad-daily-aqi.csv`. You may also upload `README.md` if you want the project instructions visible in GitHub.
4. Scroll down and click **Commit changes**.

### 3. Deploy with Streamlit

1. Open https://share.streamlit.io/.
2. Sign in (GitHub is convenient) and authorize Streamlit to access the repository.
3. Click **Create app**.
4. Select your repository: `airscope-aqi-dashboard`.
5. Select branch: `main`.
6. Set the main file path to `airscope_app.py`.
7. Click **Deploy**.
8. Wait for the build to finish. Streamlit will provide a public URL ending in `streamlit.app`.

If GitHub asks for a README or license, those are optional. The `README.md` included here can also be uploaded.

### 4. Updating the app later

When you change a file in GitHub and commit the change, Streamlit Community Cloud detects the update and redeploys the app. You do not need Colab, LocalTunnel, Cloudflare Tunnel, or ngrok.

## B. Run locally on Windows

1. Install Python 3.10 or 3.11 from https://www.python.org/downloads/.
2. Extract this ZIP file.
3. Open Command Prompt in the extracted `AirScope_AQI_Dashboard` folder.
4. Install packages:

   ```bash
   py -m pip install -r requirements.txt
   ```

5. Start the dashboard:

   ```bash
   py -m streamlit run airscope_app.py
   ```

6. Your browser should open at `http://localhost:8501`.

## Input file format

For your own AQI data or other students' data, upload a CSV or Excel file with at least these two columns:

| date | AQI |
|---|---:|
| 15 Aug 2026 | 84 |
| 16 Aug 2026 | 88 |

Column names are case-insensitive. Dates can include a year; if the year is omitted, the app uses the year selected in the sidebar.

## Dashboard pages

1. **AQI Overview** – average, maximum, minimum, median, daily trend, and category counts.
2. **Historical Trends** – daily AQI, optional exponential moving average (EMA), monthly averages, and descriptive statistics.
3. **Category Analysis** – category counts, percentages, pie chart, and histogram.
4. **Calendar Heatmap** – calendar-style view with day numbers and AQI represented by cell colour.
5. **Location Comparison** – compare the main dataset with other students' uploaded datasets.
6. **Data Explorer** – filter by category, inspect records, and download the filtered data as CSV.

## Troubleshooting

- **App build fails:** Open the app's management page on Streamlit Community Cloud and inspect the build logs. Confirm that `requirements.txt` and `airscope_app.py` are in the repository root.
- **No data appears:** Confirm the CSV is in the same repository folder as `airscope_app.py`, or upload a CSV/Excel file in the app sidebar.
- **Wrong date interpretation:** Use dates with an explicit year, such as `15 Aug 2026`, and set the sidebar year correctly for dates without a year.
- **Private student data:** Do not upload personal or confidential data to a public repository. For private data, use a private repository and confirm the hosting account's access settings before deployment.


## Updating the deployed dashboard

1. Extract the ZIP.
2. In your existing GitHub repository `airscope-aqi-dashboard`, replace `airscope_app.py` and `requirements.txt` with the versions in this folder. Keep the existing CSV file.
3. Commit the changes to the `main` branch.
4. Streamlit Community Cloud detects the commit and redeploys the existing app. Open **Manage app → Logs** to monitor the build.
5. Set the app's Python version to **3.12** in Advanced settings before redeploying.

The app uses daily AQI records only. It does not fabricate hourly values or pollutant concentrations.


## Updated dataset note (5 Dec 2026)
The included dataset now has one additional Ghaziabad reading: AQI 290 at 11:00 AM IST on 5 Dec 2026, reported on AQI247 using the CPCB National AQI scale. This is an intraday reading, not a completed daily average. The 90 historical observations (15 Aug–12 Nov 2026) remain attributed to India in Data. No values are invented for 13 Nov–4 Dec. See the Excel workbook's "Source Notes" sheet for provenance and comparability details.


## Dataset provenance note
The dataset contains the original daily observations through 12 Nov 2026. Daily values from 13 Nov through 5 Dec 2026 are randomly generated synthetic demonstration values for academic dashboard visualization. They are explicitly marked in the `Source`, `Observation type`, and `Notes` columns. Do not describe them as measured CPCB or monitoring-station data.
