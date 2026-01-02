"""
REST API for Air Quality Data
Built with Flask
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, CITIES, validate_config
from logger import setup_logger
import time

logger = setup_logger("api")

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# ============================================================
# DATABASE HELPER FUNCTIONS
# ============================================================

def get_db_connection(retries=3, delay=1):
    """Get database connection with retries"""
    attempt = 0
    while attempt < retries:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return conn
        except Exception as e:
            attempt += 1
            if attempt < retries:
                logger.warning(f"Database connection failed (Attempt {attempt}/{retries}). Retrying...")
                time.sleep(delay)
            else:
                logger.error(f"Database connection error after {retries} attempts: {str(e)}")
                return None


def error_response(message, status_code=400):
    """Return standardized error response"""
    return jsonify({"error": message}), status_code


def success_response(data, message="Success"):
    """Return standardized success response"""
    return jsonify({
        "status": "success",
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }), 200


# ============================================================
# API ROUTES
# ============================================================

@app.route("/", methods=["GET"])
def index():
    """API root endpoint with available routes"""
    return jsonify({
        "status": "online",
        "app": "Air Quality API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "This help message",
            "GET /health": "API health status",
            "GET /cities": "List all available cities",
            "GET /latest/<city>": "Latest AQI data for city",
            "GET /history/<city>": "Historical data for city (with filters)",
            "GET /summary/<city>": "Summary statistics for city",
            "GET /compare": "Compare multiple cities",
        },
        "example_queries": {
            "latest": "/latest/Mumbai",
            "history": "/history/Mumbai?days=7",
            "hourly": "/history/Mumbai?hours=24&limit=10",
            "summary": "/summary/Mumbai?days=30",
            "compare": "/compare?cities=Mumbai,Delhi,Bangalore",
        }
    }), 200


@app.route("/health", methods=["GET"])
def health():
    """Check API and database health"""
    try:
        conn = get_db_connection()
        if not conn:
            return error_response("Database unavailable", 503)
        
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM air_quality_raw")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        
        return success_response({
            "api": "healthy",
            "database": "connected",
            "records_in_db": count
        }), 200
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return error_response("Health check failed", 500)


@app.route("/cities", methods=["GET"])
def get_cities():
    """Get list of all available cities"""
    return success_response(list(CITIES.keys()), "Available cities"), 200


@app.route("/latest/<city>", methods=["GET"])
def get_latest(city):
    """
    Get latest air quality data for a city
    
    Query params:
    - limit (int): Number of records (default: 1)
    """
    try:
        limit = request.args.get("limit", 1, type=int)
        limit = min(limit, 100)  # Max 100 records
        
        conn = get_db_connection()
        if not conn:
            return error_response("Database connection failed", 503)
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            SELECT timestamp_utc, pm25, pm10, aqi, city, created_at
            FROM air_quality_raw
            WHERE city = %s
            ORDER BY timestamp_utc DESC
            LIMIT %s
        """
        
        cur.execute(query, (city, limit))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        if not rows:
            return error_response(f"No data found for city: {city}", 404)
        
        # Convert datetime objects to strings
        data = [{**row, 
                'timestamp_utc': row['timestamp_utc'].isoformat() if row['timestamp_utc'] else None,
                'created_at': row['created_at'].isoformat() if row['created_at'] else None}
               for row in rows]
        
        return success_response(data, f"Latest {len(data)} records for {city}"), 200
        
    except Exception as e:
        logger.error(f"Error getting latest data: {str(e)}")
        return error_response(f"Error: {str(e)}", 500)


@app.route("/history/<city>", methods=["GET"])
def get_history(city):
    """
    Get historical air quality data for a city
    
    Query params:
    - days (int): Number of past days (default: 7)
    - hours (int): Number of past hours (overrides days)
    - limit (int): Max records to return (default: 1000)
    """
    try:
        days = request.args.get("days", 7, type=int)
        hours = request.args.get("hours", None, type=int)
        limit = request.args.get("limit", 1000, type=int)
        limit = min(limit, 10000)  # Max 10000 records
        
        conn = get_db_connection()
        if not conn:
            return error_response("Database connection failed", 503)
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Calculate time range
        if hours:
            start_time = datetime.utcnow() - timedelta(hours=hours)
        else:
            start_time = datetime.utcnow() - timedelta(days=days)
        
        query = """
            SELECT timestamp_utc, pm25, pm10, aqi, city, created_at
            FROM air_quality_raw
            WHERE city = %s AND timestamp_utc >= %s
            ORDER BY timestamp_utc DESC
            LIMIT %s
        """
        
        cur.execute(query, (city, start_time, limit))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        if not rows:
            return error_response(f"No data found for city: {city}", 404)
        
        data = [{**row, 
                'timestamp_utc': row['timestamp_utc'].isoformat() if row['timestamp_utc'] else None,
                'created_at': row['created_at'].isoformat() if row['created_at'] else None}
               for row in rows]
        
        period = f"{hours} hours" if hours else f"{days} days"
        return success_response(data, f"Historical data for {city} ({period})"), 200
        
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return error_response(f"Error: {str(e)}", 500)


@app.route("/summary/<city>", methods=["GET"])
def get_summary(city):
    """
    Get summary statistics for a city
    
    Query params:
    - days (int): Number of past days (default: 30)
    """
    try:
        days = request.args.get("days", 30, type=int)
        
        conn = get_db_connection()
        if not conn:
            return error_response("Database connection failed", 503)
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        start_time = datetime.utcnow() - timedelta(days=days)
        
        query = """
            SELECT 
                COUNT(*) as total_records,
                AVG(pm25)::FLOAT as avg_pm25,
                MAX(pm25)::FLOAT as max_pm25,
                MIN(pm25)::FLOAT as min_pm25,
                AVG(pm10)::FLOAT as avg_pm10,
                MAX(pm10)::FLOAT as max_pm10,
                MIN(pm10)::FLOAT as min_pm10,
                AVG(aqi)::FLOAT as avg_aqi,
                MAX(aqi)::FLOAT as max_aqi,
                MIN(aqi)::FLOAT as min_aqi
            FROM air_quality_raw
            WHERE city = %s AND timestamp_utc >= %s
        """
        
        cur.execute(query, (city, start_time))
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        if not row or row['total_records'] == 0:
            return error_response(f"No data found for city: {city}", 404)
        
        # Convert to regular dict and round values
        data = dict(row)
        for key in ['avg_pm25', 'max_pm25', 'min_pm25', 'avg_pm10', 'max_pm10', 'min_pm10', 'avg_aqi', 'max_aqi', 'min_aqi']:
            if data[key]:
                data[key] = round(float(data[key]), 2)
        
        return success_response(data, f"Summary for {city} ({days} days)"), 200
        
    except Exception as e:
        logger.error(f"Error getting summary: {str(e)}")
        return error_response(f"Error: {str(e)}", 500)


@app.route("/compare", methods=["GET"])
def compare_cities():
    """
    Compare latest data across multiple cities
    
    Query params:
    - cities (str): Comma-separated city names (required)
    """
    try:
        cities_param = request.args.get("cities", "")
        if not cities_param:
            return error_response("cities parameter is required (comma-separated)", 400)
        
        requested_cities = [c.strip() for c in cities_param.split(",")]
        
        conn = get_db_connection()
        if not conn:
            return error_response("Database connection failed", 503)
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        comparison = {}
        for city in requested_cities:
            query = """
                SELECT timestamp_utc, pm25, pm10, aqi, city
                FROM air_quality_raw
                WHERE city = %s
                ORDER BY timestamp_utc DESC
                LIMIT 1
            """
            
            cur.execute(query, (city,))
            row = cur.fetchone()
            
            if row:
                comparison[city] = {
                    'timestamp_utc': row['timestamp_utc'].isoformat() if row['timestamp_utc'] else None,
                    'pm25': round(float(row['pm25']), 2) if row['pm25'] else None,
                    'pm10': round(float(row['pm10']), 2) if row['pm10'] else None,
                    'aqi': round(float(row['aqi']), 2) if row['aqi'] else None,
                }
            else:
                comparison[city] = {"error": "No data found"}
        
        cur.close()
        conn.close()
        
        return success_response(comparison, f"Comparison for {len(requested_cities)} cities"), 200
        
    except Exception as e:
        logger.error(f"Error comparing cities: {str(e)}")
        return error_response(f"Error: {str(e)}", 500)


@app.route("/aqi-level/<float:aqi_value>", methods=["GET"])
def get_aqi_level(aqi_value):
    """
    Get AQI health assessment based on AQI value
    Uses European AQI scale
    """
    if aqi_value < 0:
        return error_response("AQI value must be >= 0", 400)
    
    # European AQI Scale
    if aqi_value <= 50:
        level = "Good"
        color = "green"
        health = "No health effects expected"
    elif aqi_value <= 100:
        level = "Fair"
        color = "yellow"
        health = "Sensitive people may experience health effects"
    elif aqi_value <= 150:
        level = "Moderate"
        color = "orange"
        health = "Members of sensitive groups may experience health effects"
    elif aqi_value <= 200:
        level = "Poor"
        color = "red"
        health = "Most people may begin to experience health effects"
    else:
        level = "Very Poor"
        color = "dark-red"
        health = "General public likely to be affected"
    
    return success_response({
        "aqi_value": aqi_value,
        "level": level,
        "color": color,
        "health_info": health
    }), 200


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return error_response("Endpoint not found", 404)


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    logger.error(f"Server error: {str(error)}")
    return error_response("Internal server error", 500)


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":
    # Validate configuration
    if not validate_config(["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]):
        exit(1)
        
    logger.info("=" * 60)
    logger.info("AIR QUALITY REST API - STARTING")
    logger.info("=" * 60)
    logger.info("Server: http://localhost:5000")
    logger.info("Docs: http://localhost:5000/")
    logger.info("=" * 60)
    
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
