from pathlib import Path
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# AirScope: Interactive AQI Analytics Dashboard
# Python backend + Streamlit frontend
# ------------------------------------------------------------

st.set_page_config(
    page_title="AirScope | AQI Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# A compact green/white theme inspired by the professor's demo.
st.markdown("""
<style>
    .stApp { background: #f5f8f6; }
    [data-testid="stSidebar"] { background: #123c32; }
    [data-testid="stSidebar"] * { color: #f4faf6 !important; }
    .block-container { padding-top: 1.5rem; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e2ebe5;
        padding: 15px 18px; border-radius: 12px;
    }
    div[data-testid="stMetricLabel"] { color: #52665c; }
    div[data-testid="stMetricValue"] { color: #173f34; }
    .section-note { color: #64756d; font-size: 0.92rem; }
</style>
""", unsafe_allow_html=True)

CATEGORY_ORDER = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
CATEGORY_COLORS = {
    "Good": "#3a9d5d",
    "Satisfactory": "#9acb54",
    "Moderate": "#f2cf4a",
    "Poor": "#ef963d",
    "Very Poor": "#df5b4d",
    "Severe": "#8f3342",
}

def classify_aqi(value):
    """Convert a numerical AQI value into its category."""
    if pd.isna(value):
        return "Unknown"
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Satisfactory"
    if value <= 200:
        return "Moderate"
    if value <= 300:
        return "Poor"
    if value <= 400:
        return "Very Poor"
    return "Severe"


def standardize_columns(frame, default_year):
    """Find date/AQI columns, standardize their names and clean the data."""
    df = frame.copy()
    df.columns = [str(c).strip() for c in df.columns]
    lower_map = {c.lower().strip(): c for c in df.columns}

    date_col = next((lower_map[k] for k in ["date", "datetime", "day"] if k in lower_map), None)
    aqi_col = next((lower_map[k] for k in ["aqi", "air quality index", "air_quality_index"] if k in lower_map), None)

    if date_col is None or aqi_col is None:
        raise ValueError(
            "I could not identify the required columns. Please provide columns named "
            "'date' and 'AQI' (capitalization does not matter)."
        )

    out = df[[date_col, aqi_col]].copy()
    out.columns = ["Date", "AQI"]

    # Some versions of the supplied dataset contain dates such as '15 Aug'
    # without a year. For those, use the year selected in the sidebar.
    parsed = pd.to_datetime(out["Date"], errors="coerce", dayfirst=True, format="mixed")
    missing = parsed.isna()
    if missing.any():
        parsed_missing = pd.to_datetime(
            out.loc[missing, "Date"].astype(str) + f" {default_year}",
            errors="coerce",
            dayfirst=True,
            format="mixed",
        )
        parsed.loc[missing] = parsed_missing

    # If a date was parsed without a year (e.g. 15 Aug), pandas may use
    # the current year. The explicit no-year check below assigns default_year.
    no_year_mask = out["Date"].astype(str).str.match(
        r"^\s*\d{1,2}[\s/-]+[A-Za-z]{3,9}\s*$", na=False
    )
    if no_year_mask.any():
        parsed_no_year = pd.to_datetime(
            out.loc[no_year_mask, "Date"].astype(str) + f" {default_year}",
            errors="coerce",
            dayfirst=True,
            format="mixed",
        )
        parsed.loc[no_year_mask] = parsed_no_year

    out["Date"] = parsed
    out["AQI"] = pd.to_numeric(out["AQI"], errors="coerce")
    out = out.dropna(subset=["Date", "AQI"])
    out = out.sort_values("Date").drop_duplicates(subset=["Date"], keep="last")
    out["Category"] = out["AQI"].apply(classify_aqi)
    return out.reset_index(drop=True)


def read_uploaded_file(uploaded_file, default_year):
    if uploaded_file.name.lower().endswith(".csv"):
        raw = pd.read_csv(uploaded_file)
    else:
        raw = pd.read_excel(uploaded_file)
    return standardize_columns(raw, default_year)


def make_ema(data, span):
    return data["AQI"].ewm(span=span, adjust=False).mean()


# -------------------------- Sidebar --------------------------
st.sidebar.markdown("## 🌿 AirScope")
st.sidebar.caption("Interactive AQI analytics")
st.sidebar.markdown("---")

default_year = st.sidebar.number_input(
    "Year for dates without a year", min_value=2000, max_value=2100, value=2026
)

uploaded = st.sidebar.file_uploader(
    "Upload AQI data (CSV or Excel)",
    type=["csv", "xlsx", "xls"],
    help="Required columns: date and AQI. The app calculates the other fields.",
)

st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    [
        "AQI Overview",
        "Historical Trends",
        "Category Analysis",
        "Calendar Heatmap",
        "Location Comparison",
        "Data Explorer",
    ],
)

# Load the supplied earlier CSV automatically if it sits beside this app.
local_csv = Path(__file__).with_name("india-in-data-ghaziabad-daily-aqi.csv")

try:
    if uploaded is not None:
        main_df = read_uploaded_file(uploaded, int(default_year))
        source_label = uploaded.name
    elif local_csv.exists():
        main_df = standardize_columns(pd.read_csv(local_csv), int(default_year))
        source_label = local_csv.name
    else:
        main_df = None
        source_label = "No file loaded"
except Exception as exc:
    main_df = None
    source_label = "File could not be loaded"
    st.error(f"Data loading issue: {exc}")

st.title("AirScope")
st.markdown(
    '<p class="section-note">Explore daily air-quality patterns, trends and AQI categories.</p>',
    unsafe_allow_html=True,
)

if main_df is None or main_df.empty:
    st.warning(
        "Upload your AQI CSV to begin. It must contain two columns: "
        "**date** and **AQI**. No sample readings are generated by this app."
    )
    st.stop()

# -------------------------- Filters --------------------------
min_date = main_df["Date"].min().date()
max_date = main_df["Date"].max().date()

st.sidebar.markdown("### Filters")
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = main_df[
    (main_df["Date"].dt.date >= start_date)
    & (main_df["Date"].dt.date <= end_date)
].copy()

if filtered.empty:
    st.warning("No observations are available in the selected date range.")
    st.stop()

st.caption(f"Data source: {source_label}  ·  {len(filtered)} observations in selected range")

# -------------------------- Page 1: Overview --------------------------
if page == "AQI Overview":
    st.subheader("Air quality overview")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Average AQI", f"{filtered['AQI'].mean():.1f}")
    c2.metric("Highest AQI", f"{filtered['AQI'].max():.0f}")
    c3.metric("Lowest AQI", f"{filtered['AQI'].min():.0f}")
    c4.metric("Median AQI", f"{filtered['AQI'].median():.1f}")
    c5.metric("Observations", f"{len(filtered)}")

    latest = filtered.sort_values("Date").iloc[-1]
    st.markdown("#### Latest available observation in this date range")
    a, b, c = st.columns(3)
    a.metric("Date", latest["Date"].strftime("%d %b %Y"))
    b.metric("AQI", f"{latest['AQI']:.0f}")
    c.metric("Category", latest["Category"])

    left, right = st.columns([1.7, 1])
    with left:
        fig = px.line(
            filtered, x="Date", y="AQI", markers=True,
            title="Daily AQI trend",
            color_discrete_sequence=["#17836b"],
        )
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        counts = (
            filtered["Category"].value_counts()
            .reindex(CATEGORY_ORDER, fill_value=0)
            .rename_axis("Category").reset_index(name="Days")
        )
        fig = px.bar(
            counts, x="Days", y="Category", orientation="h",
            title="Days by AQI category",
            color="Category", color_discrete_map=CATEGORY_COLORS,
            category_orders={"Category": CATEGORY_ORDER},
        )
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.info(
        "This dataset contains daily AQI values only. Pollutant concentrations "
        "(PM2.5, PM10, NO₂, SO₂, CO and O₃), hourly readings and live AQI are not "
        "shown because those fields are not present in the uploaded file."
    )

# -------------------------- Page 2: Trends --------------------------
elif page == "Historical Trends":
    st.subheader("Historical AQI trends")
    show_ema = st.checkbox("Show exponential moving average (EMA)", value=True)
    ema_span = st.slider("EMA span (number of observations)", 2, 30, 7, disabled=not show_ema)

    chart_df = filtered.sort_values("Date").copy()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=chart_df["Date"], y=chart_df["AQI"],
        mode="lines+markers", name="Daily AQI",
        line=dict(color="#16836b", width=2),
    ))
    if show_ema:
        fig.add_trace(go.Scatter(
            x=chart_df["Date"], y=make_ema(chart_df, ema_span),
            mode="lines", name=f"EMA ({ema_span})",
            line=dict(color="#e29b35", width=3),
        ))
    fig.update_layout(
        title="Daily AQI with optional exponential moving average",
        xaxis_title="Date", yaxis_title="AQI",
        hovermode="x unified", plot_bgcolor="white", paper_bgcolor="white",
    )
    st.plotly_chart(fig, use_container_width=True)

    monthly = (
        chart_df.set_index("Date")["AQI"].resample("MS").mean()
        .dropna().rename("Average AQI").reset_index()
    )
    if not monthly.empty:
        fig = px.bar(
            monthly, x="Date", y="Average AQI",
            title="Monthly average AQI",
            color_discrete_sequence=["#29977e"],
        )
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Statistical summary")
    st.dataframe(
        chart_df["AQI"].describe().rename("AQI").to_frame(),
        use_container_width=True,
    )

# -------------------------- Page 3: Categories --------------------------
elif page == "Category Analysis":
    st.subheader("AQI category analysis")
    counts = (
        filtered["Category"].value_counts()
        .reindex(CATEGORY_ORDER, fill_value=0)
        .rename_axis("Category").reset_index(name="Days")
    )
    counts["Percentage"] = (counts["Days"] / len(filtered) * 100).round(1)

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            counts, x="Category", y="Days", color="Category",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"Category": CATEGORY_ORDER},
            title="Number of days in each category",
        )
        fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        nonzero = counts[counts["Days"] > 0]
        fig = px.pie(
            nonzero, names="Category", values="Days",
            title="Share of observed days",
            color="Category", color_discrete_map=CATEGORY_COLORS,
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(counts, hide_index=True, use_container_width=True)
    fig = px.histogram(
        filtered, x="AQI", nbins=15, title="Distribution of daily AQI values",
        color_discrete_sequence=["#29977e"],
    )
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

# -------------------------- Page 4: Calendar --------------------------
elif page == "Calendar Heatmap":
    st.subheader("Calendar heatmap")
    available_months = sorted(filtered["Date"].dt.to_period("M").unique())
    month_labels = [str(m) for m in available_months]
    selected_month = st.selectbox("Choose month", month_labels)
    period = pd.Period(selected_month, freq="M")
    month_df = filtered[filtered["Date"].dt.to_period("M") == period].copy()

    first_day = period.start_time
    days_in_month = period.days_in_month
    # Monday=0 ... Sunday=6, matching the weekday labels below.
    start_weekday = first_day.weekday()
    rows = int(np.ceil((start_weekday + days_in_month) / 7))
    z = np.full((rows, 7), np.nan)
    text = np.full((rows, 7), "", dtype=object)

    aqi_by_day = {d.Date.day: d.AQI for d in month_df.itertuples()}
    for day in range(1, days_in_month + 1):
        position = start_weekday + day - 1
        r, c = divmod(position, 7)
        text[r, c] = str(day)
        if day in aqi_by_day:
            z[r, c] = aqi_by_day[day]

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        y=[f"Week {i+1}" for i in range(rows)],
        text=text,
        texttemplate="%{text}",
        customdata=z,
        colorscale=[
            [0.0, "#e5f3a8"], [0.25, "#f5d65b"],
            [0.5, "#f3a24b"], [0.75, "#e56b4f"], [1.0, "#9c3545"]
        ],
        colorbar=dict(title="AQI"),
        hovertemplate="Day: %{text}<br>AQI: %{z:.0f}<extra></extra>",
        connectgaps=False,
    ))
    fig.update_layout(
        title=f"Daily AQI calendar — {period.strftime('%B %Y')}",
        yaxis_autorange="reversed",
        plot_bgcolor="white", paper_bgcolor="white",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each cell is a calendar day. The number is the day of the month; colour represents AQI.")

# -------------------------- Page 5: Location comparison --------------------------
elif page == "Location Comparison":
    st.subheader("Compare AQI across locations")
    st.write(
        "Upload one or more additional student/location CSV files. Each file must "
        "contain date and AQI columns. The app will compare daily and average AQI."
    )
    comparison_files = st.file_uploader(
        "Upload other locations' files",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
        key="comparison_upload",
    )

    location_frames = [("Ghaziabad (main file)", filtered[["Date", "AQI"]].copy())]
    for file in comparison_files:
        try:
            other = read_uploaded_file(file, int(default_year))
            location_frames.append((Path(file.name).stem, other[["Date", "AQI"]].copy()))
        except Exception as exc:
            st.error(f"{file.name}: {exc}")

    if len(location_frames) == 1:
        st.info("Upload another location's dataset to activate the comparison chart.")
    else:
        combined = []
        for location, frame in location_frames:
            temp = frame.copy()
            temp["Location"] = location
            combined.append(temp)
        compare_df = pd.concat(combined, ignore_index=True)
        avg = compare_df.groupby("Location", as_index=False)["AQI"].mean()
        left, right = st.columns(2)
        with left:
            fig = px.bar(
                avg, x="Location", y="AQI", color="Location",
                title="Average AQI by location",
            )
            fig.update_layout(showlegend=False, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            fig = px.line(
                compare_df, x="Date", y="AQI", color="Location",
                markers=True, title="Daily AQI comparison",
            )
            fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(avg.round(1), hide_index=True, use_container_width=True)

# -------------------------- Page 6: Data Explorer --------------------------
elif page == "Data Explorer":
    st.subheader("Data explorer")
    category_options = [c for c in CATEGORY_ORDER if c in filtered["Category"].unique()]
    selected_categories = st.multiselect(
        "Filter by AQI category",
        options=category_options,
        default=category_options,
    )
    table_df = filtered[filtered["Category"].isin(selected_categories)].copy()
    table_df["Date"] = table_df["Date"].dt.strftime("%d %b %Y")
    st.write(f"Showing **{len(table_df)}** rows")
    st.dataframe(table_df, hide_index=True, use_container_width=True)

    csv_bytes = table_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered data as CSV",
        data=csv_bytes,
        file_name="airscope_filtered_aqi.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption(
    "AirScope prototype · Calculations are performed in Python from the uploaded data. "
    "No missing AQI or pollutant readings are fabricated."
)
