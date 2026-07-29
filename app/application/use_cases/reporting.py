import time
from app.infrastructure.celery_app import celery_app
from app.infrastructure.logging.logger import logger

@celery_app.task(
    bind=True, 
    name="generate_risk_report",
    autoretry_for=(Exception,),
    retry_kwargs={'max_retries': 3},
    retry_backoff=True
)
def generate_risk_report(self, run_id: str, admin_email: str):
    """
    Simulates a long-running report generation task.
    """
    logger.info(f"Starting report generation for run_id {run_id}. Task ID: {self.request.id}")
    
    # Simulate heavy work (e.g. fetching from DB, formatting PDF/Excel)
    time.sleep(10)
    
    logger.info(f"Report for run_id {run_id} generated successfully. Sent to {admin_email}.")
    
    return {
        "status": "COMPLETED",
        "run_id": run_id,
        "download_url": f"https://s3.amazonaws.com/data-sentinel/reports/{self.request.id}.pdf"
    }
