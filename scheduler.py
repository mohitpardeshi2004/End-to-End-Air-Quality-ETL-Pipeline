"""
Scheduler for Air Quality Data Pipeline
Automatically fetches and loads data at configured intervals
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import signal
import sys
from fetch_air_quality_v2 import fetch_all_cities
from load_to_db_v2 import load_latest_files
from logger import setup_logger
from config import validate_config

logger = setup_logger("scheduler")

# Scheduler instance
scheduler = None


def fetch_job():
    """Job to fetch air quality data"""
    logger.info("=" * 60)
    logger.info("📡 FETCH JOB STARTED")
    logger.info("=" * 60)
    success = fetch_all_cities()
    logger.info("=" * 60)
    logger.info(f"✅ FETCH JOB COMPLETED - Success: {success}")
    logger.info("=" * 60)


def load_job():
    """Job to load data to database"""
    logger.info("=" * 60)
    logger.info("💾 LOAD JOB STARTED")
    logger.info("=" * 60)
    load_latest_files()
    logger.info("=" * 60)
    logger.info("✅ LOAD JOB COMPLETED")
    logger.info("=" * 60)


def combined_job():
    """Combined fetch and load job"""
    logger.info("=" * 60)
    logger.info("🔄 COMBINED JOB STARTED (FETCH + LOAD)")
    logger.info("=" * 60)
    fetch_all_cities()
    load_latest_files()
    logger.info("=" * 60)
    logger.info("✅ COMBINED JOB COMPLETED")
    logger.info("=" * 60)


def start_scheduler(
    fetch_hour=None, 
    fetch_minute=0, 
    load_hour=None, 
    load_minute=30,
    combined=True,
    interval_minutes=60
):
    """
    Start the scheduler with specified jobs
    
    Args:
        fetch_hour (int): Hour to run fetch job (0-23) or None to disable
        fetch_minute (int): Minute to run fetch job (0-59)
        load_hour (int): Hour to run load job (0-23) or None to disable
        load_minute (int): Minute to run load job (0-59)
        combined (bool): Run both fetch and load together at interval
        interval_minutes (int): Interval in minutes for combined job (default: 60 = every hour)
    """
    
    global scheduler
    
    try:
        scheduler = BackgroundScheduler()
        
        # Mode 1: Separate scheduled times for fetch and load
        if fetch_hour is not None and load_hour is not None and not combined:
            logger.info("🔧 Scheduler Mode: SEPARATE JOBS")
            logger.info(f"   • Fetch at {fetch_hour:02d}:{fetch_minute:02d} daily")
            logger.info(f"   • Load at {load_hour:02d}:{load_minute:02d} daily")
            
            scheduler.add_job(
                fetch_job,
                CronTrigger(hour=fetch_hour, minute=fetch_minute),
                id='fetch_job',
                name='Fetch Air Quality Data',
                replace_existing=True
            )
            
            scheduler.add_job(
                load_job,
                CronTrigger(hour=load_hour, minute=load_minute),
                id='load_job',
                name='Load Data to Database',
                replace_existing=True
            )
        
        # Mode 2: Combined job at regular intervals
        if combined:
            logger.info("🔧 Scheduler Mode: COMBINED JOB")
            logger.info(f"   • Fetch + Load every {interval_minutes} minute(s)")
            
            scheduler.add_job(
                combined_job,
                'interval',
                minutes=interval_minutes,
                id='combined_job',
                name='Fetch and Load Data',
                replace_existing=True,
                next_run_time=datetime.now()  # Run immediately on start
            )
        
        logger.info("\n🚀 Starting scheduler...")
        scheduler.start()
        
        # Print scheduled jobs
        logger.info("\n📅 Scheduled Jobs:")
        for job in scheduler.get_jobs():
            logger.info(f"   • {job.name}")
        
        logger.info("\n✅ Scheduler is running. Press Ctrl+C to stop.\n")
        
        # Keep the scheduler running
        try:
            while True:
                pass
        except KeyboardInterrupt:
            logger.info("\n⏹️  Shutting down scheduler...")
            stop_scheduler()
            
    except Exception as e:
        logger.error(f"❌ Scheduler error: {str(e)}", exc_info=True)
        sys.exit(1)


def stop_scheduler():
    """Stop the scheduler gracefully"""
    global scheduler
    if scheduler and scheduler.running:
        scheduler.shutdown()
        logger.info("✅ Scheduler stopped successfully")
        sys.exit(0)


def schedule_fetch_only(hour=0, minute=0):
    """Schedule only fetch job at specific time daily"""
    logger.info(f"📡 Setting up FETCH ONLY at {hour:02d}:{minute:02d} daily")
    start_scheduler(
        fetch_hour=hour,
        fetch_minute=minute,
        load_hour=None,
        combined=False
    )


def schedule_load_only(hour=1, minute=0):
    """Schedule only load job at specific time daily"""
    logger.info(f"💾 Setting up LOAD ONLY at {hour:02d}:{minute:02d} daily")
    start_scheduler(
        fetch_hour=None,
        fetch_minute=0,
        load_hour=hour,
        load_minute=minute,
        combined=False
    )


def schedule_separate(fetch_time="00:00", load_time="00:30"):
    """
    Schedule fetch and load at different times
    
    Args:
        fetch_time (str): Time for fetch in HH:MM format
        load_time (str): Time for load in HH:MM format
    """
    fetch_h, fetch_m = map(int, fetch_time.split(":"))
    load_h, load_m = map(int, load_time.split(":"))
    
    logger.info(f"📡 Fetch at {fetch_time}, 💾 Load at {load_time}")
    start_scheduler(
        fetch_hour=fetch_h,
        fetch_minute=fetch_m,
        load_hour=load_h,
        load_minute=load_m,
        combined=False
    )


def schedule_combined(interval_minutes=60):
    """
    Schedule combined fetch+load job at regular intervals
    
    Args:
        interval_minutes (int): Interval in minutes (default: 60 = hourly)
    """
    logger.info(f"🔄 Setting up combined job every {interval_minutes} minute(s)")
    start_scheduler(combined=True, interval_minutes=interval_minutes)


if __name__ == "__main__":
    logger.info("\n" + "=" * 60)
    logger.info("🌍 AIR QUALITY PROJECT - SCHEDULER")
    logger.info("=" * 60)
    
    logger.info("=" * 60)
    
    # Validate configuration
    if not validate_config(["DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD"]):
        sys.exit(1)
    
    # Choose scheduling mode:
    
    # Option 1: Run fetch + load together every hour
    schedule_combined(interval_minutes=60)
    
    # Option 2: Run fetch + load together every 30 minutes
    # schedule_combined(interval_minutes=30)
    
    # Option 3: Separate times - fetch at 00:00, load at 00:30 daily
    # schedule_separate(fetch_time="00:00", load_time="00:30")
    
    # Option 4: Only fetch at 00:00 daily
    # schedule_fetch_only(hour=0, minute=0)
    
    # Option 5: Only load at 01:00 daily
    # schedule_load_only(hour=1, minute=0)
