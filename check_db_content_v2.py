import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "air_quality_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "2004")

try:
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    cur = conn.cursor()
    
    # Check if table exists
    cur.execute("SELECT to_regclass('air_quality_raw');")
    if not cur.fetchone()[0]:
        print("Table 'air_quality_raw' does not exist.")
        conn.close()
        exit(0)

    # Count rows per city
    cur.execute("""
        SELECT city, COUNT(*) 
        FROM air_quality_raw 
        GROUP BY city 
        ORDER BY city
    """)
    rows = cur.fetchall()
    
    if not rows:
        print("Table 'air_quality_raw' is empty.")
    else:
        print("Data found in database:")
        for city, count in rows:
            print(f"- {city}: {count} records")
            
    conn.close()

except psycopg2.OperationalError:
    print("Could not connect to database. Is PostgreSQL running?")
except Exception as e:
    print(f"An error occurred: {e}")
