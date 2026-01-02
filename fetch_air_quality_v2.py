"""
Improved Air Quality Fetcher with error handling and configuration management
"""

import requests
import json
import concurrent.futures
from datetime import datetime
from config import API_BASE_URL, API_TIMEOUT, CITIES, OUTPUT_DIR
from logger import setup_logger

logger = setup_logger("fetch_air_quality")


def fetch_air_quality(city_name="Mumbai"):
    """
    Fetch air quality data for specified city
    
    Args:
        city_name (str): City name from CITIES config
        
    Returns:
        bool: True if successful, False otherwise
    """
    
    try:
        logger.info(f"🚀 Starting air quality fetch for {city_name}...")
        
        # Validate city
        if city_name not in CITIES:
            logger.error(f"❌ City '{city_name}' not found in configuration")
            logger.info(f"Available cities: {', '.join(CITIES.keys())}")
            return False
        
        # Get coordinates
        coords = CITIES[city_name]
        latitude = coords["latitude"]
        longitude = coords["longitude"]
        
        # Build API URL
        url = (
            f"{API_BASE_URL}"
            f"?latitude={latitude}&longitude={longitude}"
            "&hourly=pm10,pm2_5,european_aqi"
            "&timezone=auto"
        )
        
        logger.info(f"➡ Calling API for {city_name}: {url}")
        
        # Make API request
        response = requests.get(url, timeout=API_TIMEOUT)
        response.raise_for_status()  # Raise exception for bad status codes
        
        logger.info("✅ API call successful")
        
        data = response.json()
        
        # Validate response structure
        if "hourly" not in data or "time" not in data.get("hourly", {}):
            logger.error("⚠️ Invalid API response structure")
            return False
        
        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        pm25 = hourly.get("pm2_5", [])
        pm10 = hourly.get("pm10", [])
        aqi = hourly.get("european_aqi", [])
        
        # Show preview
        if times:
            logger.info("\n📊 Sample record:")
            logger.info(f"   Time   : {times[0]}")
            logger.info(f"   PM2.5  : {pm25[0] if pm25 else 'N/A'}")
            logger.info(f"   PM10   : {pm10[0] if pm10 else 'N/A'}")
            logger.info(f"   AQI    : {aqi[0] if aqi else 'N/A'}")
            logger.info(f"   Total records: {len(times)}")
        else:
            logger.warning("⚠️ No hourly data found in response")
            return False
        
        # Save to file
        now = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{OUTPUT_DIR}air_quality_raw_{city_name.lower()}_{now}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"💾 Data saved to {filename}")
        return True
        
    except requests.exceptions.Timeout:
        logger.error(f"❌ API request timed out (timeout: {API_TIMEOUT}s)")
        return False
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection error - check internet connection")
        return False
    except requests.exceptions.HTTPError as e:
        logger.error(f"❌ HTTP error: {e.response.status_code} - {e.response.text}")
        return False
    except json.JSONDecodeError:
        logger.error("❌ Invalid JSON response from API")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}", exc_info=True)
        return False


def fetch_all_cities():
    """Fetch data for all configured cities in parallel"""
    logger.info("🌍 Fetching air quality for all cities (Parallel)...")
    
    cities_list = list(CITIES.keys())
    success_count = 0
    
    # Use ThreadPoolExecutor to fetch concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        # Submit all tasks
        future_to_city = {executor.submit(fetch_air_quality, city): city for city in cities_list}
        
        # Process results as they complete
        for future in concurrent.futures.as_completed(future_to_city):
            city = future_to_city[future]
            try:
                if future.result():
                    success_count += 1
            except Exception as e:
                logger.error(f"❌ Exception fetching {city}: {e}")
            logger.info("-" * 20)
    
    logger.info(f"✅ Completed: {success_count}/{len(CITIES)} cities successful")
    return success_count == len(CITIES)


if __name__ == "__main__":
    # Fetch single city
    # fetch_air_quality("Mumbai")
    
    # Or fetch all cities
    fetch_all_cities()
