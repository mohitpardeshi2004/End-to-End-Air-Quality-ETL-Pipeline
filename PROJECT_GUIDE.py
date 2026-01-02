"""
PROJECT SETUP AND LAUNCH GUIDE
Air Quality Data Pipeline - Complete Project
"""

# ============================================================
# PART 1: ENVIRONMENT SETUP
# ============================================================

"""
STEP 1: Install Dependencies
------------------------------
Run in PowerShell:

cd "C:\Users\Mohit Pardeshi\OneDrive\Desktop\air_quality_project"
pip install -r requirements.txt

STEP 2: Configure Database (Optional)
--------------------------------------
If you have PostgreSQL set up, configure it in .env file:

DB_HOST=localhost
DB_PORT=5432
DB_NAME=air_quality_db
DB_USER=postgres
DB_PASSWORD=2004

To create the database and table:
- Use: fetch_air_quality_v2.py to create logs/ and data/ folders
- Use: load_to_db_v2.py to auto-create the table in PostgreSQL
"""

# ============================================================
# PART 2: RUNNING THE PROJECT
# ============================================================

"""
OPTION A: DEMO MODE (No database required - Quick Start!)
----------------------------------------------------------
Perfect for testing and development

1. Run the Demo API:
   python api_demo.py

2. Then in your browser or another terminal:
   http://localhost:5000/
   http://localhost:5000/cities
   http://localhost:5000/latest/Mumbai


OPTION B: FULL PROJECT (With database)
---------------------------------------
Requires PostgreSQL to be installed and running

Terminal 1 - Start the Scheduler (fetches and loads data):
   python scheduler.py

Terminal 2 - Start the REST API:
   python api.py

Terminal 3 - Test the API:
   Invoke-WebRequest http://localhost:5000/ -UseBasicParsing


OPTION C: INDIVIDUAL OPERATIONS
--------------------------------
Fetch air quality data only:
   python fetch_air_quality_v2.py

Load data to database only:
   python load_to_db_v2.py

Run old versions (if needed):
   python fetch_air_quality.py
   python load_to_db.py
"""

# ============================================================
# PART 3: PROJECT STRUCTURE
# ============================================================

"""
air_quality_project/
├── api.py                          # REST API (requires database)
├── api_demo.py                     # Demo API (no database needed)
├── scheduler.py                    # Automated scheduling
├── fetch_air_quality.py            # Original fetch script
├── fetch_air_quality_v2.py         # Improved fetch with error handling
├── load_to_db.py                   # Original database loader
├── load_to_db_v2.py                # Improved loader with error handling
├── config.py                       # Configuration settings
├── logger.py                       # Logging setup
├── .env                            # Environment variables
├── .env.example                    # Template for .env
├── requirements.txt                # Python dependencies
├── run_scheduler.bat               # Windows scheduler launcher
├── run_scheduler.sh                # Linux/Mac scheduler launcher
├── API_DOCS.py                     # API documentation
├── SCHEDULER_README.py             # Scheduler documentation
├── PROJECT_GUIDE.py                # This file
└── data/                           # Downloaded JSON files
"""

# ============================================================
# PART 4: DEMO API ENDPOINTS (No Database)
# ============================================================

"""
GET http://localhost:5000/
Returns: API info and available endpoints

GET http://localhost:5000/health
Returns: API health status

GET http://localhost:5000/cities
Returns: List of cities

GET http://localhost:5000/latest/Mumbai
Returns: Latest demo air quality data

GET http://localhost:5000/compare
Returns: Comparison of all demo cities
"""

# ============================================================
# PART 5: FULL API ENDPOINTS (With Database)
# ============================================================

"""
GET /                              - API info
GET /health                        - API health check
GET /cities                        - List available cities
GET /latest/<city>                 - Latest data for city
GET /history/<city>?days=7         - Historical data (7 days)
GET /summary/<city>?days=30        - Statistics (30 days)
GET /compare?cities=Mumbai,Delhi   - Compare multiple cities
GET /aqi-level/<value>             - AQI assessment
"""

# ============================================================
# PART 6: QUICK TEST COMMANDS (PowerShell)
# ============================================================

"""
# Test Demo API
python api_demo.py

# In another terminal, test endpoints:
Invoke-WebRequest http://localhost:5000/ -UseBasicParsing | ConvertFrom-Json

# Test cities endpoint
Invoke-WebRequest http://localhost:5000/cities -UseBasicParsing | ConvertFrom-Json

# Test latest data
Invoke-WebRequest http://localhost:5000/latest/Mumbai -UseBasicParsing | ConvertFrom-Json

# Test comparison
Invoke-WebRequest http://localhost:5000/compare -UseBasicParsing | ConvertFrom-Json

# Test health
Invoke-WebRequest http://localhost:5000/health -UseBasicParsing | ConvertFrom-Json
"""

# ============================================================
# PART 7: SCHEDULER MODES
# ============================================================

"""
The scheduler (scheduler.py) supports multiple modes:

1. Combined Job Every Hour (DEFAULT):
   schedule_combined(interval_minutes=60)

2. Every 30 Minutes:
   schedule_combined(interval_minutes=30)

3. Separate Times (Fetch at 00:00, Load at 00:30):
   schedule_separate(fetch_time="00:00", load_time="00:30")

4. Fetch Only (Daily at 9 AM):
   schedule_fetch_only(hour=9, minute=0)

5. Load Only (Daily at 1 AM):
   schedule_load_only(hour=1, minute=0)

Edit scheduler.py and uncomment your preferred schedule.
"""

# ============================================================
# PART 8: TROUBLESHOOTING
# ============================================================

"""
Problem: ImportError: No module named 'psycopg2'
Solution: pip install psycopg2-binary>=2.8.6

Problem: PostgreSQL connection refused
Solution: 
- Make sure PostgreSQL server is running
- Check DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD in .env

Problem: Unicode encoding error on Windows
Solution: Use api_demo.py instead of api.py for quick testing

Problem: Port 5000 already in use
Solution: Change port in api.py or api_demo.py (search for port=5000)

Problem: No data in database
Solution: 
- Run fetch_air_quality_v2.py first to fetch data
- Then run load_to_db_v2.py to load it to database
"""

# ============================================================
# PART 9: PROJECT FLOW DIAGRAM
# ============================================================

"""
AIR QUALITY DATA PIPELINE

    Open-Meteo API
         |
         v
    fetch_air_quality_v2.py
         |
         v
    data/ (JSON files)
         |
         v
    load_to_db_v2.py
         |
         v
    PostgreSQL Database
         |
         v
    REST API (api.py)
         |
         v
    Power BI Dashboard

Orchestrated by: scheduler.py (Background service)
"""

# ============================================================
# PART 10: NEXT STEPS
# ============================================================

"""
Phase 1: TESTING (Done)
- Installed dependencies
- Created REST API
- Set up configuration management
- Added logging

Phase 2: DEPLOYMENT (Next)
- Set up PostgreSQL database
- Configure .env with DB credentials
- Run scheduler to fetch real data
- Query API endpoints

Phase 3: ADVANCED FEATURES
- Build web dashboard (React/Vue)
- Add email alerts for high AQI
- Create data export (CSV, Excel)
- Add machine learning predictions
- Deploy to cloud (AWS, Azure, Google Cloud)
"""

print("""
================================================================
     AIR QUALITY PROJECT - SETUP AND LAUNCH GUIDE
================================================================

QUICK START:
1. pip install -r requirements.txt
2. python api_demo.py
3. Open http://localhost:5000 in your browser

DEMO MODE:
- No database required
- See sample data and test all endpoints
- Perfect for development and testing

FULL MODE:
- Requires PostgreSQL
- Automatic data fetching every hour
- Real-time API with persistent data

See this file for complete documentation.
================================================================
""")
