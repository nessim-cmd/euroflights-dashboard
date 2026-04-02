import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from databricks import sql
from dotenv import load_dotenv
import os

load_dotenv()

# ── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="EuroFlights Dashboard",
    page_icon="✈️",
    layout="wide"
)

# ── Connection ──────────────────────────────────────────────────────
@st.cache_resource
def get_connection():
    return sql.connect(
        server_hostname=os.getenv("DATABRICKS_SERVER_HOSTNAME"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN")
    )

@st.cache_data(ttl=1800)
def load_table(query):
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall_arrow().to_pandas()

# ── Load all Gold tables ─────────────────────────────────────────────
@st.cache_data(ttl=1800)
def load_all_data():
    top_airlines   = load_table("SELECT * FROM euroflights.gold.top_airlines")
    by_country     = load_table("SELECT * FROM euroflights.gold.flights_by_country")
    performance    = load_table("SELECT * FROM euroflights.gold.airline_performance")
    status_country = load_table("SELECT * FROM euroflights.gold.status_by_country")
    hourly         = load_table("SELECT * FROM euroflights.gold.hourly_activity")
    routes         = load_table("SELECT * FROM euroflights.gold.route_estimator")
    flights_map    = load_table("SELECT * FROM euroflights.gold.flights_map")
    return top_airlines, by_country, performance, status_country, hourly, routes, flights_map

# ── Header ───────────────────────────────────────────────────────────
st.title("✈️ EuroFlights — Live Analytics Dashboard")
st.markdown("Real-time European flight data pipeline · Bronze → Silver → Gold · Databricks + Delta Lake")
st.divider()

# ── Load data ────────────────────────────────────────────────────────
with st.spinner("Loading live data from Databricks..."):
    top_airlines, by_country, performance, status_country, hourly, routes, flights_map = load_all_data()

# ── KPI Row ──────────────────────────────────────────────────────────
total_flights       = int(by_country["total_flights"].sum())
total_countries     = len(by_country)
top_airline         = top_airlines.iloc[0]["airline_code"]
top_airline_flights = int(top_airlines.iloc[0]["total_flights"])
avg_speed           = round(float(performance["avg_speed_kmh"].mean()), 1)
flights_in_air      = len(flights_map)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("✈️ Total Tracked", f"{total_flights:,}")
col2.metric("🛫 In Air Now", f"{flights_in_air:,}")
col3.metric("🌍 Countries", total_countries)
col4.metric("🏆 Top Airline", top_airline, f"{top_airline_flights} flights")
col5.metric("💨 Avg Speed", f"{avg_speed} km/h")

st.divider()

# ── Live Flight Map ───────────────────────────────────────────────────
st.subheader("🗺️ Live Flight Map — Europe")
st.markdown(f"Showing **{flights_in_air:,}** flights currently in the air · colored by flight status")

color_map = {
    "CRUISING":             "#00CC96",
    "CLIMBING_DESCENDING":  "#FFA500",
    "TAKEOFF_LANDING":      "#EF553B"
}

fig_map = px.scatter_map(
    flights_map,
    lat="latitude",
    lon="longitude",
    color="flight_status",
    hover_name="callsign",
    hover_data={
        "origin_country": True,
        "altitude_ft":    True,
        "speed_kmh":      True,
        "latitude":       False,
        "longitude":      False,
        "flight_status":  False
    },
    color_discrete_map=color_map,
    zoom=4,
    center={"lat": 48, "lon": 10},
    height=600,
    title="Live European Flights"
)
fig_map.update_layout(
    map_style="carto-darkmatter",
    margin={"r": 0, "t": 40, "l": 0, "b": 0},
    legend_title_text="Status"
)
st.plotly_chart(fig_map, use_container_width=True)

st.divider()

# ── Row 1: Top Airlines + Flights by Country ─────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏆 Top 10 Airlines")
    fig = px.bar(
        top_airlines,
        x="airline_code",
        y="total_flights",
        color="avg_speed_kmh",
        color_continuous_scale="Blues",
        labels={
            "airline_code":   "Airline",
            "total_flights":  "Flights",
            "avg_speed_kmh":  "Avg Speed (km/h)"
        },
        title="Busiest Airlines over Europe"
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🌍 Flights by Country (Top 15)")
    fig2 = px.bar(
        by_country.head(15),
        x="total_flights",
        y="origin_country",
        orientation="h",
        color="in_air",
        color_continuous_scale="Greens",
        labels={
            "origin_country": "Country",
            "total_flights":  "Total Flights",
            "in_air":         "In Air"
        },
        title="Top Countries by Air Traffic"
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Flight Status Pie + Hourly Activity ────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Flight Status Breakdown")
    status_totals = status_country.groupby("flight_status")["total_flights"].sum().reset_index()
    fig3 = px.pie(
        status_totals,
        names="flight_status",
        values="total_flights",
        color_discrete_sequence=px.colors.qualitative.Set2,
        title="Current Flight Status Distribution"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("🕐 Hourly Activity")
    hourly_total = hourly.groupby("hour_of_day")["total_flights"].sum().reset_index()
    fig4 = px.line(
        hourly_total,
        x="hour_of_day",
        y="total_flights",
        markers=True,
        labels={
            "hour_of_day":   "Hour of Day",
            "total_flights": "Total Flights"
        },
        title="Flight Activity by Hour (UTC)"
    )
    fig4.update_traces(line_color="#1f77b4", line_width=3)
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Airline Performance ────────────────────────────────────────
st.subheader("⚡ Airline Performance")
col1, col2 = st.columns([2, 1])

with col1:
    fig5 = px.scatter(
        performance,
        x="avg_speed_kmh",
        y="avg_altitude_ft",
        size="total_flights",
        color="airline_code",
        hover_name="airline_code",
        labels={
            "avg_speed_kmh":   "Avg Speed (km/h)",
            "avg_altitude_ft": "Avg Altitude (ft)",
            "total_flights":   "Total Flights"
        },
        title="Speed vs Altitude by Airline (bubble size = number of flights)"
    )
    st.plotly_chart(fig5, use_container_width=True)

with col2:
    st.markdown("**Top 10 Fastest Airlines**")
    st.dataframe(
        performance[["airline_code", "avg_speed_kmh", "avg_altitude_ft", "total_flights"]]
        .head(10)
        .reset_index(drop=True),
        use_container_width=True
    )

# ── Route Estimator ───────────────────────────────────────────────────
st.divider()
st.subheader("🛣️ Route Time Estimator")
st.markdown("Estimated flight duration based on **real average speeds** from today's live data")

countries = sorted(routes["origin"].unique().tolist())
col1, col2 = st.columns(2)

with col1:
    origin = st.selectbox(
        "🛫 Origin",
        countries,
        index=countries.index("France") if "France" in countries else 0
    )
with col2:
    destinations = [c for c in countries if c != origin]
    destination  = st.selectbox("🛬 Destination", destinations)

route_data = routes[
    (routes["origin"] == origin) &
    (routes["destination"] == destination)
]

if not route_data.empty:
    row = route_data.iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("📏 Distance",           f"{int(row['distance_km'])} km")
    c2.metric("💨 Avg Speed",           f"{row['avg_speed_kmh']} km/h")
    c3.metric("⏱️ Estimated Duration",  row["estimated_duration"])

# ── Footer ────────────────────────────────────────────────────────────
st.divider()
st.caption("Pipeline: OpenSky API → Databricks Delta Lake (Bronze → Silver → Gold) · Refreshes every 30 min · Built by Nessim Bennasr")