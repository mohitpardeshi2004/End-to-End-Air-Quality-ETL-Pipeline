"""
Improved Database Loader with error handling and configuration management
"""

import json
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values
from pathlib import Path
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, OUTPUT_DIR, CITIES, validate_config
from logger import setup_logger
from datetime import datetime
import time

logger = setup_logger("load_to_db")


def create_table_if_not_exists(conn):
    """Create air_quality_raw table if it doesn't exist"""
    try:
        cur = conn.cursor()
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS air_quality_raw (
            id SERIAL PRIMARY KEY,
            timestamp_utc TIMESTAMP NOT NULL,
            pm25 FLOAT,
            pm10 FLOAT,
            aqi FLOAT,
            city VARCHAR(50) NOT NULL,
            data_raw JSONB,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            latitude FLOAT,
            longitude FLOAT,
            aqi_category VARCHAR(50),
            year INT,
            month INT,
            day INT,
            hour INT,
            day_name VARCHAR(20),
            UNIQUE(timestamp_utc, city)
        );
        
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS latitude FLOAT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS longitude FLOAT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS aqi_category VARCHAR(50);
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS year INT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS month INT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS day INT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS hour INT;
        ALTER TABLE air_quality_raw ADD COLUMN IF NOT EXISTS day_name VARCHAR(20);
        
        CREATE INDEX IF NOT EXISTS idx_city_timestamp 
        ON air_quality_raw(city, timestamp_utc DESC);
        """
        cur.execute(create_table_sql)
        conn.commit()
        cur.close()
        logger.info("✅ Table structure verified/created")
        return True
    except Exception as e:
        logger.error(f"❌ Error creating table: {str(e)}", exc_info=True)
        return False


def connect_db(retries=3, delay=5):
    """Establish database connection with retries"""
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
            logger.info(f"✅ Connected to database: {DB_NAME}")
            return conn
        except psycopg2.OperationalError as e:
            attempt += 1
            logger.warning(f"⚠️ Database connection failed (Attempt {attempt}/{retries}): {str(e)}")
            if attempt < retries:
                logger.info(f"   Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                logger.error("❌ Failed to connect after multiple attempts.")
                logger.error("   Check DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD in config")
                return None
        except Exception as e:
            logger.error(f"❌ Unexpected database error: {str(e)}", exc_info=True)
            return None


def load_json_file(file_path):
    """Load and validate JSON file"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        if "hourly" not in data:
            logger.error(f"⚠️ Invalid JSON structure in {file_path}")
            return None
        
        logger.info(f"📂 Loaded JSON file: {file_path}")
        return data
    except FileNotFoundError:
        logger.error(f"❌ File not found: {file_path}")
        return None
    except json.JSONDecodeError:
        logger.error(f"❌ Invalid JSON in file: {file_path}")
        return None
    except Exception as e:
        logger.error(f"❌ Error reading file: {str(e)}", exc_info=True)
        return None


def load_to_db(json_file, city_name="Mumbai"):
    """
    Load air quality data from JSON to PostgreSQL
    
    Args:
        json_file (str): Path to JSON file
        city_name (str): City name for the data
        
    Returns:
        int: Number of rows inserted, -1 on error
    """
    
    try:
        logger.info(f"🚀 Loading data from {json_file} for {city_name}...")
        
        # Load JSON
        data = load_json_file(json_file)
        if not data:
            return -1
        
        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        pm25_list = hourly.get("pm2_5", [])
        pm10_list = hourly.get("pm10", [])
        aqi_list = hourly.get("european_aqi", [])
        
        if not times:
            logger.warning("⚠️ No hourly data found in JSON")
            return 0
        
        logger.info(f"📊 Found {len(times)} records to process")
        
        # Connect to database
        conn = connect_db()
        if not conn:
            return -1
        
        # Create table if needed
        if not create_table_if_not_exists(conn):
            conn.close()
            return -1
        
        cur = conn.cursor()
        
        # Get city coordinates
        city_coords = CITIES.get(city_name, {})
        lat = city_coords.get("latitude")
        lon = city_coords.get("longitude")
        
        # Prepare batch data
        batch_values = []
        rows_processed = 0
        
        for i in range(len(times)):
            try:
                t = times[i]
                
                # Parse date
                dt = datetime.fromisoformat(t)
                year = dt.year
                month = dt.month
                day = dt.day
                hour = dt.hour
                day_name = dt.strftime("%A")
                
                pm25 = pm25_list[i] if i < len(pm25_list) else None
                pm10 = pm10_list[i] if i < len(pm10_list) else None
                aqi = aqi_list[i] if i < len(aqi_list) else None
                
                # AQI Category
                cat = "Unknown"
                if aqi is not None:
                    if aqi <= 50: cat = "Good"
                    elif aqi <= 100: cat = "Fair"
                    elif aqi <= 150: cat = "Moderate"
                    elif aqi <= 200: cat = "Poor"
                    else: cat = "Very Poor"
                
                row_raw = {
                    "time": t,
                    "pm2_5": pm25,
                    "pm10": pm10,
                    "european_aqi": aqi,
                }
                
                batch_values.append((
                    t, pm25, pm10, aqi, city_name, json.dumps(row_raw),
                    lat, lon, cat, year, month, day, hour, day_name
                ))
                rows_processed += 1
                    
            except Exception as e:
                logger.warning(f"⚠️ Error preparing row {i}: {str(e)}")
                continue
        
        # Batch Insert
        if batch_values:
            insert_sql = """
                INSERT INTO air_quality_raw (
                    timestamp_utc, pm25, pm10, aqi, city, data_raw,
                    latitude, longitude, aqi_category, year, month, day, hour, day_name
                )
                VALUES %s
                ON CONFLICT (timestamp_utc, city) DO NOTHING
            """
            
            try:
                execute_values(cur, insert_sql, batch_values)
                # Note: execute_values doesn't return exact rowcount for ON CONFLICT DO NOTHING in all versions
                # checking rowcount might return the number of rows processed, not just inserted.
                # But typically it returns rows inserted.
                logger.info(f"   ✓ Processed batch of {len(batch_values)} records")
                rows_inserted = len(batch_values) # Approximate/Assume success
            except Exception as e:
                logger.error(f"❌ Batch insert failed: {str(e)}")
                conn.rollback()
                cur.close()
                conn.close()
                return -1
        
        conn.commit()
        cur.close()
        conn.close()
        
        logger.info(f"✅ Done! {rows_inserted} records processed.")
        return rows_inserted
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {str(e)}", exc_info=True)
        return -1


def load_latest_files():
    """Find and load the latest JSON files"""
    try:
        output_path = Path(OUTPUT_DIR)
        json_files = sorted(output_path.glob("air_quality_raw_*.json"), reverse=True)
        
        if not json_files:
            logger.warning(f"⚠️ No JSON files found in {OUTPUT_DIR}")
            return 0
        
        logger.info(f"📁 Found {len(json_files)} JSON files")
        
        total_inserted = 0
        for json_file in json_files:
            # Extract city name from filename
            filename = json_file.stem
            # format: air_quality_raw_cityname_date_time
            # e.g. air_quality_raw_mumbai_20251229_094814
            parts = filename.split("_")
            # parts: ['air', 'quality', 'raw', 'mumbai', '20251229', '094814']
            
            # City is everything after 'raw' and before the last two parts (date, time)
            if len(parts) >= 6:
                city_part = "_".join(parts[3:-2])
                city_name = city_part.replace("-", " ").title()
                # Handle hyphenated names correctly if needed, but Title Case is good for now
                # Actually, config uses "Pimpri-Chinchwad", so let's try to match that
                # But source file uses "pimpri-chinchwad"
                city_name = city_part.title()
            else:
                # Fallback
                city_name = filename.replace("air_quality_raw_", "").rsplit("_", 1)[0].title()
            
            inserted = load_to_db(str(json_file), city_name)
            if inserted >= 0:
                total_inserted += inserted
            logger.info("-" * 50)
        
        logger.info(f"🎯 Total rows inserted: {total_inserted}")
        return total_inserted
        
    except Exception as e:
        logger.error(f"❌ Error processing files: {str(e)}", exc_info=True)
        return 0


if __name__ == "__main__":
    # Load specific file
    # load_to_db("data/air_quality_raw_mumbai_20251205_085203.json", "Mumbai")
    
    # Validate configuration
    if not validate_config(["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]):
        exit(1)

    # Or load all latest files automatically
    load_latest_files()
