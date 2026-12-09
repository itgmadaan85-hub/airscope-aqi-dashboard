from pathlib import Path
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# Air Quality Analysis: Interactive AQI Analytics Dashboard
# Python backend + Streamlit frontend
# ------------------------------------------------------------

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ["#16836b", "#e5a13a", "#4778a8", "#c95d55", "#8064a2"]

st.set_page_config(
    page_title="Air Quality Analysis | AQI Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# A compact green/white theme inspired by the professor's demo.
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
    .stApp { background: #f3f7f5; font-family: 'DM Sans', sans-serif; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg,#123c32 0%,#0c2d26 100%); }
    [data-testid="stSidebar"] * { color: #f4faf6 !important; }
    /* Keep text readable inside light sidebar form controls */
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] [data-testid="stNumberInput"] input,
    [data-testid="stSidebar"] [data-testid="stDateInput"] input {
        color: #183d33 !important;
        -webkit-text-fill-color: #183d33 !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section * {
        color: #183d33 !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] button {
        color: #183d33 !important;
        border-color: #cbd8d1 !important;
    }
    .block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; max-width: 1500px; }
    h1 { color:#123c32; font-weight:800; letter-spacing:-1.2px; }
    h2,h3 { color:#173f34; font-weight:700; letter-spacing:-.35px; }
    div[data-testid="stMetric"] { background:linear-gradient(145deg,#ffffff,#f8fbf9); border:1px solid #dce9e1; padding:17px 18px; border-radius:16px; box-shadow:0 4px 16px rgba(20,65,49,.045); }
    div[data-testid="stMetricLabel"] { color:#64766d; font-weight:600; }
    div[data-testid="stMetricValue"] { color:#123c32; font-weight:800; }
    .section-note { color:#65766e; font-size:1rem; margin-top:-.6rem; }
    .hero { position:relative; overflow:hidden; display:flex; align-items:center; justify-content:space-between; gap:24px; background:radial-gradient(circle at 82% 20%,rgba(83,213,174,.28),transparent 27%),linear-gradient(115deg,#102f39 0%,#145b57 55%,#16836b 100%); color:white; padding:30px 34px; border:1px solid rgba(255,255,255,.12); border-radius:22px; margin:4px 0 22px 0; box-shadow:0 14px 34px rgba(14,58,55,.18); }
    .hero-copy { position:relative; z-index:1; }
    .hero .eyebrow { color:#a9e6d1; font-size:.72rem; font-weight:800; letter-spacing:2px; margin-bottom:9px; }
    .hero h2 { color:white; margin:0 0 8px 0; font-size:2rem; line-height:1.12; letter-spacing:-.8px; }
    .hero p { color:#e0f3ec; margin:0; font-size:1rem; max-width:650px; }
    .hero-mark { display:flex; align-items:center; gap:13px; flex-shrink:0; color:#d8f4e9; font-size:.65rem; line-height:1.45; letter-spacing:1.4px; font-weight:800; }
    .hero-orbit { width:82px; height:82px; border:1px solid rgba(211,255,237,.75); border-radius:50%; display:grid; place-items:center; box-shadow:0 0 0 9px rgba(214,255,239,.08),0 0 0 18px rgba(214,255,239,.045),inset 0 0 22px rgba(214,255,239,.14); }
    .hero-orbit span { font-size:1.2rem; font-weight:800; letter-spacing:1px; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] button { background:#eaf3ef !important; border:1px solid #c8d9d1 !important; color:#173f34 !important; min-width:2rem !important; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] button svg { color:#173f34 !important; fill:#173f34 !important; stroke:#173f34 !important; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover { background:#d6e9e0 !important; border-color:#91b9a7 !important; }
    [data-testid="stSidebar"] [data-testid="stNumberInput"] input { font-weight:700 !important; }
    @media (max-width: 760px) {
        .hero { padding:23px 22px; }
        .hero-mark { display:none; }
        .hero h2 { font-size:1.55rem; }
    }
    div[data-testid="stPlotlyChart"] { background:white; border:1px solid #e2ebe5; border-radius:16px; padding:8px 8px 2px 8px; box-shadow:0 4px 18px rgba(20,65,49,.035); }
    div[data-testid="stDataFrame"] { border:1px solid #e2ebe5; border-radius:12px; overflow:hidden; }
    .stButton button, .stDownloadButton button { border-radius:10px; font-weight:600; }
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
st.sidebar.markdown("## 🌿 Air Quality Analysis")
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
        "AQI Scatter & Patterns",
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

st.markdown(
    '<div class="hero"><div class="hero-copy"><div class="eyebrow">GHAZIABAD · DAILY AIR QUALITY INSIGHTS</div><h2>Air Quality Analysis</h2><p>See air quality. Understand the trend. Explore daily patterns, seasonal shifts and AQI categories.</p></div><div class="hero-mark"><div class="hero-orbit"><span> AQI </span></div><small>DATA-DRIVEN<br/>AIR INSIGHTS</small></div></div>',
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
    a.metric("Date ★", latest["Date"].strftime("%d %b %Y"), help="★ marks the latest available date in the selected date range.")
    b.metric("AQI", f"{latest['AQI']:.0f}")
    c.metric("Category", latest["Category"])
    st.caption("★ identifies the latest available date within the selected date range.")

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
        gauge_color = CATEGORY_COLORS.get(latest["Category"], "#16836b")
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=float(latest["AQI"]),
            number={"font": {"size": 34, "color": "#173f34"}},
            title={"text": "Latest AQI level", "font": {"size": 15, "color": "#52665d"}},
            gauge={
                "axis": {"range": [0, 500], "tickwidth": 1, "tickcolor": "#8da79a", "tickfont": {"size": 9}},
                "bar": {"color": gauge_color, "thickness": .28},
                "bgcolor": "white", "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "#e3f2e8"},
                    {"range": [50, 100], "color": "#edf5df"},
                    {"range": [100, 200], "color": "#fff5d8"},
                    {"range": [200, 300], "color": "#ffead7"},
                    {"range": [300, 400], "color": "#fbe1df"},
                    {"range": [400, 500], "color": "#f0dfe4"},
                ],
            },
        ))
        gauge.update_layout(height=220, margin=dict(l=18, r=18, t=42, b=4), paper_bgcolor="white")
        st.plotly_chart(gauge, use_container_width=True, config={"displayModeBar": False})
        st.caption(f"Latest reading: **{latest['Category']}** · {latest['Date'].strftime('%d %b %Y')}")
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

    st.markdown("#### Daily readings by month")
    st.caption(
        "Each dot is one observation. The horizontal marker shows that month's "
        "average; this chart is not a standard-deviation plot."
    )
    chart_df["Month"] = chart_df["Date"].dt.strftime("%b %Y")
    monthly_means = chart_df.groupby("Month", sort=False)["AQI"].mean().rename("Monthly average")
    month_order = chart_df["Month"].drop_duplicates().tolist()
    fig = px.strip(
        chart_df, x="Month", y="AQI", color="Category",
        color_discrete_map=CATEGORY_COLORS,
        category_orders={"Month": month_order, "Category": CATEGORY_ORDER},
        hover_data={"Date": "|%d %b %Y", "AQI": ":.0f", "Category": True},
        title="Every daily AQI reading, grouped by month",
    )
    for month_name, mean_value in monthly_means.items():
        fig.add_shape(
            type="line", x0=month_name, x1=month_name,
            y0=mean_value, y1=mean_value,
            xref="x", yref="y",
            line=dict(color="#173f34", width=4),
        )
    fig.update_traces(marker=dict(size=10, opacity=.82, line=dict(width=1, color="white")))
    fig.update_layout(
        height=410, margin=dict(l=20, r=20, t=65, b=25),
        xaxis_title="Month", yaxis_title="Daily AQI",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
        legend_title_text="AQI category",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Statistical summary")
    st.dataframe(
        chart_df["AQI"].describe().rename("AQI").to_frame(),
        use_container_width=True,
    )

# -------------------------- Page 3: Scatter & patterns --------------------------
elif page == "AQI Scatter & Patterns":
    st.subheader("AQI scatter & patterns")
    scatter_df = filtered.sort_values("Date").copy()
    scatter_df["Observation"] = range(1, len(scatter_df) + 1)
    left, right = st.columns([1.7, 1])
    with left:
        fig = px.scatter(
            scatter_df, x="Date", y="AQI", color="Category",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"Category": CATEGORY_ORDER},
            hover_data={"Date": "|%d %b %Y", "AQI": ":.0f", "Category": True},
            title="Daily AQI observations by category",
        )
        fig.update_traces(marker=dict(size=11, opacity=.88, line=dict(width=1,color="white")))
        if len(scatter_df) >= 2:
            x_num = scatter_df["Date"].map(pd.Timestamp.toordinal).to_numpy(dtype=float)
            y_num = scatter_df["AQI"].to_numpy(dtype=float)
            slope, intercept = np.polyfit(x_num, y_num, 1)
            fig.add_trace(go.Scatter(
                x=scatter_df["Date"], y=slope * x_num + intercept,
                mode="lines", name="Linear trend", line=dict(color="#263b36", width=2, dash="dash"),
                hoverinfo="skip",
            ))
        fig.update_layout(height=430, hovermode="closest", margin=dict(l=20,r=20,t=65,b=25),
                          xaxis_title="Observation date", yaxis_title="AQI",
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        counts_sc = (scatter_df["Category"].value_counts()
                     .reindex(CATEGORY_ORDER, fill_value=0)
                     .rename_axis("Category").reset_index(name="Days"))
        fig = px.bar(counts_sc, x="Days", y="Category", orientation="h",
                     color="Category", color_discrete_map=CATEGORY_COLORS,
                     category_orders={"Category": CATEGORY_ORDER},
                     title="Observation mix")
        fig.update_layout(showlegend=False, height=430, margin=dict(l=10,r=15,t=65,b=25),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### AQI level across the observation sequence")
    fig = px.scatter(
        scatter_df, x="Observation", y="AQI", color="Category",
        color_discrete_map=CATEGORY_COLORS,
        category_orders={"Category": CATEGORY_ORDER},
        hover_data={"Date": "|%d %b %Y", "Observation": True, "AQI": ":.0f"},
        title="Are higher AQI days becoming more frequent?",
    )
    fig.update_traces(marker=dict(size=10, opacity=.85, line=dict(width=1,color="white")))
    fig.update_layout(height=390, margin=dict(l=20,r=20,t=65,b=25),
                      xaxis_title="Observation number (chronological)", yaxis_title="AQI",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each dot represents one recorded daily AQI observation. The colours indicate the AQI category.")

# -------------------------- Page 4: Categories --------------------------
elif page == "Category Analysis":
    st.subheader("AQI category analysis")
    counts = (
        filtered["Category"].value_counts()
        .reindex(CATEGORY_ORDER, fill_value=0)
        .rename_axis("Category").reset_index(name="Days")
    )
    counts["Percentage"] = (counts["Days"] / len(filtered) * 100).round(1)

    left, right = st.columns([1.15, 1])
    with left:
        fig = px.bar(
            counts, x="Days", y="Category", color="Category", orientation="h",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"Category": CATEGORY_ORDER},
            text="Days", title="How many days fall in each AQI category",
        )
        fig.update_traces(textposition="outside", marker_line_width=0)
        fig.update_layout(showlegend=False, height=390, margin=dict(l=10,r=35,t=65,b=20),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
                          xaxis_title="Number of days", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        nonzero = counts[counts["Days"] > 0].copy()
        fig = px.pie(
            nonzero, names="Category", values="Days", hole=.62,
            title="Share of observed days", color="Category",
            color_discrete_map=CATEGORY_COLORS,
            category_orders={"Category": CATEGORY_ORDER},
        )
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          marker=dict(line=dict(color="white", width=3)))
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=65,b=20),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(counts, hide_index=True, use_container_width=True)
    st.markdown("#### AQI spread within each category")
    nonempty = filtered[filtered["Category"].isin(filtered.loc[filtered["Category"].isin(CATEGORY_ORDER), "Category"].unique())].copy()
    fig = px.strip(
        nonempty, x="Category", y="AQI", color="Category",
        color_discrete_map=CATEGORY_COLORS,
        category_orders={"Category": CATEGORY_ORDER},
        hover_data={"Date": "|%d %b %Y", "AQI": ":.0f"},
        title="Daily readings grouped by AQI category",
    )
    fig.update_traces(jitter=.28, marker=dict(size=9, opacity=.8, line=dict(width=1,color="white")))
    fig.update_layout(showlegend=False, height=410, margin=dict(l=20,r=20,t=65,b=25),
                      xaxis_title="AQI category", yaxis_title="Daily AQI",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

# -------------------------- Page 5: Calendar --------------------------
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
            [0.0, "#45a66b"], [50/500, "#45a66b"],
            [50/500, "#a8cf62"], [100/500, "#a8cf62"],
            [100/500, "#f0d34f"], [200/500, "#f0d34f"],
            [200/500, "#ef9a43"], [300/500, "#ef9a43"],
            [300/500, "#df6655"], [400/500, "#df6655"],
            [400/500, "#913f54"], [1.0, "#913f54"]
        ],
        colorbar=dict(title="AQI", tickvals=[25,75,150,250,350,450], ticktext=["Good","Satisfactory","Moderate","Poor","Very Poor","Severe"]),
        hovertemplate="Day: %{text}<br>AQI: %{z:.0f}<extra></extra>",
        connectgaps=False,
    ))
    fig.update_layout(
        title=f"Daily AQI calendar · {period.strftime('%B %Y')}",
        yaxis_autorange="reversed",
        plot_bgcolor="white", paper_bgcolor="white", height=390,
        margin=dict(l=20,r=20,t=65,b=20),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each cell is a calendar day. The number is the day of the month; colour represents AQI.")

# -------------------------- Page 6: Location comparison --------------------------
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

# -------------------------- Page 7: Data Explorer --------------------------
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
        file_name="air_quality_analysis_filtered_aqi.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("Air Quality Analysis · Daily AQI analytics and visual exploration.")
