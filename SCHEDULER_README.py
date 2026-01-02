"""
Quick reference for scheduler usage
"""

from scheduler import (
    schedule_combined,
    schedule_separate,
    schedule_fetch_only,
    schedule_load_only
)

# ============================================================
# USAGE EXAMPLES
# ============================================================

# 1️⃣  RUN EVERY HOUR (Default - Fetch + Load together)
# ============================================================
# python scheduler.py
# Runs fetch_air_quality_v2 + load_to_db_v2 every 60 minutes


# 2️⃣  RUN EVERY 30 MINUTES
# ============================================================
# In scheduler.py, change the line to:
# schedule_combined(interval_minutes=30)


# 3️⃣  SEPARATE TIMES (Fetch at 00:00, Load at 00:30 daily)
# ============================================================
# In scheduler.py, change the line to:
# schedule_separate(fetch_time="00:00", load_time="00:30")
# 
# Example times:
# schedule_separate(fetch_time="09:00", load_time="09:15")  # 9:00 AM and 9:15 AM
# schedule_separate(fetch_time="12:00", load_time="12:30")  # Noon and 12:30 PM


# 4️⃣  FETCH ONLY (Daily at specific time)
# ============================================================
# In scheduler.py, change the line to:
# schedule_fetch_only(hour=0, minute=0)
# 
# Example hours (0-23):
# schedule_fetch_only(hour=9, minute=0)    # 9:00 AM daily
# schedule_fetch_only(hour=14, minute=30)  # 2:30 PM daily


# 5️⃣  LOAD ONLY (Daily at specific time)
# ============================================================
# In scheduler.py, change the line to:
# schedule_load_only(hour=1, minute=0)
# 
# Example hours (0-23):
# schedule_load_only(hour=10, minute=0)    # 10:00 AM daily


# ============================================================
# QUICK START
# ============================================================

# Windows:
# Double-click: run_scheduler.bat

# Linux/MacOS:
# bash run_scheduler.sh

# Or directly:
# python scheduler.py


# ============================================================
# LOG FILES
# ============================================================
# All logs are saved to: logs/scheduler.log
# Check this file to see what jobs ran and when


# ============================================================
# STOPPING THE SCHEDULER
# ============================================================
# Press Ctrl+C in the terminal where scheduler is running
# It will shut down gracefully


# ============================================================
# ADVANCED CONFIGURATION
# ============================================================

# For custom scheduling, edit scheduler.py:
# 
# from scheduler import start_scheduler
# 
# # Custom: Fetch at 8 AM, Load at 9 PM daily
# start_scheduler(
#     fetch_hour=8,
#     fetch_minute=0,
#     load_hour=21,
#     load_minute=0,
#     combined=False
# )

print("""
╔════════════════════════════════════════════════════════════╗
║     AIR QUALITY SCHEDULER - QUICK REFERENCE              ║
╚════════════════════════════════════════════════════════════╝

To use the scheduler:

1. Edit scheduler.py and uncomment your preferred schedule

2. Run:
   Windows: run_scheduler.bat
   Linux/Mac: bash run_scheduler.sh
   Or: python scheduler.py

3. Check logs/scheduler.log for execution details

4. Press Ctrl+C to stop

Options:
• Every 60 minutes (default):    schedule_combined(interval_minutes=60)
• Every 30 minutes:               schedule_combined(interval_minutes=30)
• Separate times:                 schedule_separate("08:00", "08:30")
• Fetch only at 00:00:            schedule_fetch_only(hour=0, minute=0)
• Load only at 01:00:             schedule_load_only(hour=1, minute=0)
""")
