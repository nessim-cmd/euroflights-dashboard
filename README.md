# ✈️ EuroFlights — Live Flight Analytics Pipeline

> A production-grade data engineering pipeline that ingests real-time European flight data, processes it through a Bronze → Silver → Gold medallion architecture on Databricks, and serves a live analytics dashboard built with Streamlit.

![Dashboard Preview](https://img.shields.io/badge/Status-Live-brightgreen) ![Databricks](https://img.shields.io/badge/Databricks-Free%20Edition-orange) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red) ![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Enabled-blue)

---

## 🏗️ Architecture
```
OpenSky Network API (live flight data)
          ↓
  Python Ingestion Script
          ↓
  Bronze Layer — raw Delta tables (append-only)
          ↓
  Silver Layer — cleaned, enriched, typed
          ↓
  Gold Layer  — 6 analytics tables
          ↓
  Streamlit Dashboard (live charts + map)
```

Orchestrated by **Databricks Jobs** (cron: every 30 minutes)

---

## 📊 Dashboard Features

| Section | Description |
|---|---|
| 🗺️ Live Flight Map | 6,000+ flights plotted on a dark map over Europe, colored by flight status |
| 🏆 Top 10 Airlines | Busiest airlines with avg speed and altitude |
| 🌍 Flights by Country | Top 15 countries by air traffic volume |
| 📊 Flight Status | Real-time breakdown: Cruising / Climbing / Takeoff / On Ground |
| 🕐 Hourly Activity | Flight activity patterns by hour of day |
| ⚡ Airline Performance | Speed vs altitude bubble chart per airline |
| 🛣️ Route Estimator | Estimated flight duration between European cities based on real live speeds |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Data Source | OpenSky Network REST API |
| Ingestion | Python + Requests |
| Storage | Databricks Delta Lake (Unity Catalog) |
| Processing | Apache Spark 4.1 (Databricks Serverless) |
| Transformation | PySpark + Spark SQL |
| Orchestration | Databricks Jobs (cron every 30 min) |
| Dashboard | Streamlit + Plotly |
| Deployment | Streamlit Cloud |

---

## 🗂️ Project Structure
```
euroflights-dashboard/
├── app.py                  # Streamlit dashboard
├── requirements.txt        # Python dependencies
├── .env                    # Local secrets (not committed)
└── README.md

Databricks Notebooks:
├── 01_bronze_ingestion         # Fetch from API → Delta Lake
├── 02_silver_transformation    # Clean + enrich data
└── 03_gold_aggregations        # Build analytics tables
```

---

## 📐 Data Pipeline Details

### Bronze Layer
- Ingests raw flight states from OpenSky API
- Covers Europe bounding box (lat 35–60, lon -10–30)
- Stores as Delta table with metadata: `ingested_at`, `snapshot_ts`, `source`
- ~3,400 flights per snapshot

### Silver Layer
- Trims dirty callsigns
- Converts unix timestamps → readable datetime
- Converts altitude meters → feet, velocity m/s → km/h
- Adds `flight_status`: CRUISING / CLIMBING_DESCENDING / TAKEOFF_LANDING / ON_GROUND
- Extracts `airline_code` (first 3 chars of callsign)
- Drops useless columns: `sensors`, `spi`, `source`

### Gold Layer
| Table | Description |
|---|---|
| `top_airlines` | Top 10 busiest airlines with performance metrics |
| `flights_by_country` | Flight counts per country |
| `airline_performance` | Speed and altitude stats per airline |
| `status_by_country` | Flight status breakdown per country |
| `hourly_activity` | Flights per hour of day |
| `route_estimator` | Haversine-based flight time between 10 European cities |
| `flights_map` | Latest hour of flights with coordinates for map visualization |

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.11+
- Databricks Free Edition account
- OpenSky Network account

### 1. Clone the repo
```bash
git clone https://github.com/nessim-cmd/euroflights-dashboard.git
cd euroflights-dashboard
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file:
```
DATABRICKS_SERVER_HOSTNAME=your_hostname.azuredatabricks.net
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your_warehouse_id
DATABRICKS_TOKEN=your_personal_access_token
```

### 5. Run the dashboard
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 🌐 Live Demo

👉 **[View Live Dashboard](https://euroflights-dashboard-efe9yy9iq2itvfwbrmzbie.streamlit.app/)**

---

## 👤 Author

**Nessim Bennasr**
- 📧 bennasrnessim@outlook.com
- 🔗 [LinkedIn](https://linkedin.com/in/nessim-bennasr)
- 🐙 [GitHub](https://github.com/nessim-cmd)

---

## 📄 Data Source

Flight data provided by the [OpenSky Network](https://opensky-network.org) — a non-profit community-based receiver network.