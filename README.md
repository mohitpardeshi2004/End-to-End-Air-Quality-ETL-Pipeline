# India Air Quality Data Pipeline 🌍

A robust, full-stack Data Engineering project that fetches, stores, and visualizes real-time Air Quality Index (AQI) data for 25 major Indian cities.

## 🚀 Key Features

*   **ETL Pipeline**: Automated extraction from Open-Meteo API, transformation of JSON data, and loading into PostgreSQL.
*   **Performance Optimized**: Uses **parallel processing (`ThreadPoolExecutor`)** to fetch data for all cities in <3 seconds.
*   **Batch Processing**: High-speed database insertion using `psycopg2.extras.execute_values`.
*   **Scheduler**: Custom Python data orchestrator running hourly jobs with built-in retry logic and error handling.
*   **Visualization**: Power BI dashboard for historical trends and geospatial analysis.

## 🛠️ Tech Stack

*   **Language**: Python 3.12+
*   **Database**: PostgreSQL
*   **Libraries**: `psycopg2`, `requests`, `pandas`, `python-dotenv`
*   **Visualization**: Power BI

## 📂 Project Structure

```bash
├── api.py                   # Flask API to serve data
├── scheduler.py             # Main orchestrator (Run this to start)
├── fetch_air_quality_v2.py  # Data extraction module (Parallelized)
├── load_to_db_v2.py         # Data loading module (Batch Insert)
├── config.py                # Configuration & City Coordinates
├── logger.py                # Centralized Logging
└── .env                     # Credentials (Not included in repo)
```

## ⚡ How to Run

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/YOUR_USERNAME/air-quality-project.git
    cd air-quality-project
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Database**:
    Ensure PostgreSQL is running and update `.env` with your credentials (see `.env.example`).

4.  **Start the Scheduler**:
    ```bash
    python scheduler.py
    ```

## 📊 Dashboard

The Power BI dashboard connects to the PostgreSQL database (`air_quality_db`) to visualize PM2.5 and AQI trends.
