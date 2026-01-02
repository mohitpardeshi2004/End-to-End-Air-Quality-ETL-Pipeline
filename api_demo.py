"""
Simplified API for testing without database dependency
Run with: python api_demo.py
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
from config import CITIES

app = Flask(__name__)
CORS(app)

# Demo data for testing
DEMO_DATA = {
    "Mumbai": {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "pm25": 45.3,
        "pm10": 78.5,
        "aqi": 85.2,
        "city": "Mumbai"
    },
    "Delhi": {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "pm25": 120.0,
        "pm10": 180.5,
        "aqi": 150.0,
        "city": "Delhi"
    },
    "Bangalore": {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "pm25": 30.5,
        "pm10": 55.2,
        "aqi": 65.0,
        "city": "Bangalore"
    },
}


@app.route("/", methods=["GET"])
def index():
    """API root endpoint"""
    return jsonify({
        "status": "online",
        "app": "Air Quality API (Demo Mode)",
        "version": "1.0.0",
        "mode": "DEMO - No database required",
        "endpoints": {
            "GET /": "This help message",
            "GET /health": "API health status",
            "GET /cities": "List all available cities",
            "GET /latest/<city>": "Latest demo data for city",
            "GET /compare": "Compare demo data",
        }
    }), 200


@app.route("/health", methods=["GET"])
def health():
    """Health check"""
    return jsonify({
        "status": "success",
        "data": {
            "api": "healthy",
            "mode": "demo",
            "message": "Running in demo mode without database"
        }
    }), 200


@app.route("/cities", methods=["GET"])
def get_cities():
    """Get list of cities"""
    return jsonify({
        "status": "success",
        "data": list(CITIES.keys())
    }), 200


@app.route("/latest/<city>", methods=["GET"])
def get_latest(city):
    """Get latest demo data"""
    if city not in DEMO_DATA:
        return jsonify({"error": f"City {city} not in demo data"}), 404
    
    return jsonify({
        "status": "success",
        "data": [DEMO_DATA[city]]
    }), 200


@app.route("/compare", methods=["GET"])
def compare():
    """Compare cities"""
    return jsonify({
        "status": "success",
        "data": DEMO_DATA
    }), 200


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("AIR QUALITY REST API - DEMO MODE")
    print("=" * 60)
    print("Server: http://localhost:5000")
    print("Database: Not required (demo data only)")
    print("=" * 60 + "\n")
    
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
