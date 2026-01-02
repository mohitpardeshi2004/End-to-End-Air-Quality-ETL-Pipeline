"""
Configuration file for Air Quality Project
Manage all settings in one place
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============ API Configuration ============
API_BASE_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
API_TIMEOUT = 10  # seconds

# ============ City Coordinates ============
CITIES = {
    # Metro Cities (Top 5)
    "Mumbai": {"latitude": 19.0760, "longitude": 72.8777},
    "Delhi": {"latitude": 28.7041, "longitude": 77.1025},
    "Bangalore": {"latitude": 12.9716, "longitude": 77.5946},
    "Kolkata": {"latitude": 22.5726, "longitude": 88.3639},
    "Chennai": {"latitude": 13.0827, "longitude": 80.2707},
    
    # Major Cities (Tier 1)
    "Pune": {"latitude": 18.5204, "longitude": 73.8567},
    "Hyderabad": {"latitude": 17.3850, "longitude": 78.4867},
    "Ahmedabad": {"latitude": 23.0225, "longitude": 72.5714},
    "Jaipur": {"latitude": 26.9124, "longitude": 75.7873},
    "Lucknow": {"latitude": 26.8467, "longitude": 80.9462},
    
    # Important Cities (Tier 2)
    "Kanpur": {"latitude": 26.4499, "longitude": 80.3319},
    "Nagpur": {"latitude": 21.1458, "longitude": 79.0882},
    "Indore": {"latitude": 22.7196, "longitude": 75.8577},
    "Thane": {"latitude": 19.2183, "longitude": 72.9781},
    "Bhopal": {"latitude": 23.1815, "longitude": 79.9864},
    
    # Developing Cities (Tier 2)
    "Visakhapatnam": {"latitude": 17.6869, "longitude": 83.2185},
    "Patna": {"latitude": 25.5941, "longitude": 85.1376},
    "Vadodara": {"latitude": 22.3072, "longitude": 73.1812},
    "Ghaziabad": {"latitude": 28.6692, "longitude": 77.4538},
    "Ludhiana": {"latitude": 30.9010, "longitude": 75.8573},
    
    # Additional Major Cities
    "Agra": {"latitude": 27.1767, "longitude": 78.0081},
    "Nashik": {"latitude": 19.9975, "longitude": 73.7898},
    "Faridabad": {"latitude": 28.4089, "longitude": 77.3178},
    "Meerut": {"latitude": 28.9845, "longitude": 77.7064},
    "Pimpri-Chinchwad": {"latitude": 18.6298, "longitude": 73.7997},
}

# ============ Database Configuration ============
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "air_quality_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "2004")

# ============ File Configuration ============
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "data/")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============ Logging Configuration ============
LOG_DIR = os.getenv("LOG_DIR", "logs/")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

def validate_config(required_vars=None):
    """
    Validate that required environment variables are set.
    Args:
        required_vars (list): List of variable names to check.
    Returns:
        bool: True if all variables are present, False otherwise.
    """
    if required_vars is None:
        required_vars = ["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]
        
    missing = [var for var in required_vars if not os.getenv(var)]
    
    # Note: Since we have defaults for everything in this file, 
    # os.getenv might return None only if we didn't set a default above.
    # But we did set defaults. 
    # So this function is more useful if we REMOVE defaults for critical secrets
    # OR if we check the values in the module namespace.
    
    # However, for robustness, we might want to ensure they aren't empty strings if set manually.
    
    # Let's check the module attributes instead since they are already loaded
    # But accessing module attributes dynamically is tricky from inside.
    
    # Simpler approach for this specific project structure:
    # Just check if the critical values are "truthy" (not empty string or None)
    
    values = {
        "DB_HOST": DB_HOST,
        "DB_NAME": DB_NAME,
        "DB_USER": DB_USER,
        "DB_PASSWORD": DB_PASSWORD
    }
    
    missing_or_empty = [key for key in required_vars if key in values and not values[key]]
    
    if missing_or_empty:
        print("❌ CRITICAL ERROR: Missing configuration variables!")
        print(f"   Please set the following in your .env file: {', '.join(missing_or_empty)}")
        return False
    return True
