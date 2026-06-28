"""
Automated Scheduler for Weather Bot
Runs scraping and prediction tasks automatically
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime
from pathlib import Path
import time
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))

from config.config import SCHEDULER_CONFIG, SCRAPER_CONFIG
from scripts.scraper import WeatherImageScraper
from scripts.preprocessor import preprocess_image_for_prediction
from scripts.train_model import WeatherModel
from scripts.database import get_database

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)


class WeatherBotScheduler:
    """Manages automated tasks for the weather bot"""
    
    def __init__(self):
        """Initialize the scheduler"""
        self.scheduler = BackgroundScheduler(
            timezone=SCHEDULER_CONFIG['timezone'],
            job_defaults={
                'coalesce': SCHEDULER_CONFIG['coalesce'],
                'max_instances': SCHEDULER_CONFIG['max_instances'],
                'misfire_grace_time': SCHEDULER_CONFIG['misfire_grace_time']
            }
        )
        
        self.model = None
        self.db = get_database()
        self.is_running = False
        
        logger.info("Scheduler initialized")
    
    def load_model(self):
        """Load the trained model"""
        if self.model is None:
            try:
                logger.info("Loading model for scheduled predictions...")
                self.model = WeatherModel()
                
                # Find latest model
                from config.config import MODELS_DIR
                saved_models_dir = MODELS_DIR / 'saved_models'
                model_files = list(saved_models_dir.glob('*.h5'))
                
                if not model_files:
                    logger.error("No trained model found!")
                    return False
                
                latest_model = max(model_files, key=lambda p: p.stat().st_mtime)
                self.model.load_model(str(latest_model))
                logger.info(f"Model loaded: {latest_model.name}")
                return True
                
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                return False
        return True
    
    def scrape_and_predict_job(self):
        """
        Main job: Scrape images and make predictions
        This runs at scheduled intervals
        """
        logger.info("=" * 50)
        logger.info("AUTOMATED SCRAPING & PREDICTION JOB STARTED")
        logger.info("=" * 50)
        
        try:
            # Get image sources
            sources = SCRAPER_CONFIG.get('image_sources', [])
            
            if not sources:
                logger.warning("No image sources configured. Skipping scraping.")
                return
            
            # Ensure model is loaded
            if not self.load_model():
                logger.error("Cannot run predictions without model. Job aborted.")
                return
            
            # Scrape images
            logger.info(f"Scraping {len(sources)} image sources...")
            
            with WeatherImageScraper() as scraper:
                downloaded_images = []
                
                for source in sources:
                    name = source.get('name', 'unknown')
                    url = source.get('url')
                    
                    if not url:
                        continue
                    
                    logger.info(f"Scraping: {name}")
                    
                    # Create save path
                    from config.config import DATA_DIR
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    save_path = DATA_DIR / 'raw' / f"{name}_{timestamp}.jpg"
                    
                    # Scrape and download
                    success = scraper.scrape_and_download(
                        url, 
                        save_path,
                        css_selector=source.get('css_selector')
                    )
                    
                    # Log scraping result
                    self.db.insert_scraping_log(
                        source_name=name,
                        source_url=url,
                        status='success' if success else 'failed',
                        error_message=None if success else 'Failed to download',
                        image_path=str(save_path) if success else None
                    )
                    
                    if success:
                        downloaded_images.append({
                            'path': save_path,
                            'location': name
                        })
            
            logger.info(f"Downloaded {len(downloaded_images)} images")
            
            # Make predictions on downloaded images
            for img_info in downloaded_images:
                try:
                    logger.info(f"Predicting weather for: {img_info['location']}")
                    
                    # Preprocess
                    preprocessed = preprocess_image_for_prediction(img_info['path'])
                    
                    # Predict
                    start_time = time.time()
                    result = self.model.predict(preprocessed)
                    processing_time = time.time() - start_time
                    
                    logger.info(
                        f"  Result: {result['weather']} "
                        f"(confidence: {result['confidence']:.2%})"
                    )
                    
                    # Save to database
                    self.db.insert_prediction(
                        image_path=str(img_info['path']),
                        predicted_weather=result['weather'],
                        confidence=result['confidence'],
                        all_predictions=result['all_predictions'],
                        location=img_info['location'],
                        processing_time=processing_time
                    )
                    
                except Exception as e:
                    logger.error(f"Prediction failed for {img_info['location']}: {e}")
                    continue
            
            logger.info("Job completed successfully")
            
        except Exception as e:
            logger.error(f"Job failed: {e}")
            
            # Log error
            self.db.insert_system_log(
                level='ERROR',
                component='scheduler',
                message='Scraping and prediction job failed',
                details={'error': str(e)}
            )
        
        finally:
            logger.info("=" * 50)
    
    def cleanup_old_data_job(self):
        """
        Cleanup job: Remove old images and logs
        Runs daily to prevent disk space issues
        """
        logger.info("Running cleanup job...")
        
        try:
            from config.config import DATA_DIR
            import os
            from datetime import timedelta
            
            # Delete images older than 30 days
            cutoff_date = datetime.now() - timedelta(days=30)
            deleted_count = 0
            
            raw_dir = DATA_DIR / 'raw'
            if raw_dir.exists():
                for file_path in raw_dir.iterdir():
                    if file_path.is_file():
                        # Check file age
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if file_time < cutoff_date:
                            file_path.unlink()
                            deleted_count += 1
            
            logger.info(f"Cleanup complete: Deleted {deleted_count} old images")
            
        except Exception as e:
            logger.error(f"Cleanup job failed: {e}")
    
    def health_check_job(self):
        """
        Health check job: Monitor system status
        Runs every 15 minutes
        """
        try:
            health = self.db.get_system_health()
            
            if health['status'] != 'healthy':
                logger.warning(f"System health degraded: {health}")
                
                # Log warning
                self.db.insert_system_log(
                    level='WARNING',
                    component='health_check',
                    message='System health check failed',
                    details=health
                )
            else:
                logger.info("Health check passed")
                
        except Exception as e:
            logger.error(f"Health check failed: {e}")
    
    def start(self):
        """Start the scheduler"""
        if self.is_running:
            logger.warning("Scheduler already running")
            return
        
        if not SCHEDULER_CONFIG['enabled']:
            logger.info("Scheduler is disabled in config")
            return
        
        logger.info("Starting scheduler...")
        
        # Add main job: Scrape and predict
        interval_minutes = SCHEDULER_CONFIG['scrape_interval_minutes']
        self.scheduler.add_job(
            self.scrape_and_predict_job,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id='scrape_and_predict',
            name='Scrape images and make predictions',
            replace_existing=True
        )
        logger.info(f"Scheduled: Scrape & Predict (every {interval_minutes} minutes)")
        
        # Add cleanup job: Daily at 2 AM
        self.scheduler.add_job(
            self.cleanup_old_data_job,
            trigger=CronTrigger(hour=2, minute=0),
            id='cleanup',
            name='Cleanup old data',
            replace_existing=True
        )
        logger.info("Scheduled: Cleanup (daily at 2:00 AM)")
        
        # Add health check job: Every 15 minutes
        self.scheduler.add_job(
            self.health_check_job,
            trigger=IntervalTrigger(minutes=15),
            id='health_check',
            name='System health check',
            replace_existing=True
        )
        logger.info("Scheduled: Health Check (every 15 minutes)")
        
        # Start scheduler
        self.scheduler.start()
        self.is_running = True
        
        logger.info("✓ Scheduler started successfully")
        logger.info(f"Next run: {self.scheduler.get_jobs()[0].next_run_time}")
    
    def stop(self):
        """Stop the scheduler"""
        if not self.is_running:
            logger.warning("Scheduler not running")
            return
        
        logger.info("Stopping scheduler...")
        self.scheduler.shutdown(wait=True)
        self.is_running = False
        logger.info("✓ Scheduler stopped")
    
    def run_now(self, job_id: str = 'scrape_and_predict'):
        """
        Manually trigger a job immediately
        
        Args:
            job_id: ID of the job to run
        """
        try:
            job = self.scheduler.get_job(job_id)
            if job:
                logger.info(f"Manually triggering job: {job_id}")
                job.func()
            else:
                logger.error(f"Job not found: {job_id}")
        except Exception as e:
            logger.error(f"Failed to run job manually: {e}")
    
    def get_status(self) -> dict:
        """
        Get scheduler status
        
        Returns:
            Dictionary with status information
        """
        if not self.is_running:
            return {
                'running': False,
                'jobs': []
            }
        
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': str(job.next_run_time),
                'trigger': str(job.trigger)
            })
        
        return {
            'running': True,
            'jobs': jobs
        }


def run_scheduler():
    """Main function to run the scheduler"""
    logger.info("=" * 50)
    logger.info("WEATHER BOT SCHEDULER")
    logger.info("=" * 50)
    
    scheduler = WeatherBotScheduler()
    
    try:
        # Start scheduler
        scheduler.start()
        
        # Keep running
        logger.info("Scheduler running. Press Ctrl+C to stop.")
        
        while True:
            time.sleep(60)
            
    except KeyboardInterrupt:
        logger.info("\nShutdown requested...")
        scheduler.stop()
        logger.info("Scheduler stopped. Goodbye!")
    except Exception as e:
        logger.error(f"Scheduler error: {e}")
        scheduler.stop()


if __name__ == "__main__":
    run_scheduler()
