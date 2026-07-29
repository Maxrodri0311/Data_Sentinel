from fastapi import APIRouter
from pydantic import BaseModel, EmailStr
from app.application.use_cases.reporting import generate_risk_report
from celery.result import AsyncResult
from app.infrastructure.celery_app import celery_app

router = APIRouter()

class ReportRequest(BaseModel):
    run_id: str
    admin_email: EmailStr

@router.post("/generate")
async def request_report(req: ReportRequest):
    """
    Submits a background job to Celery to generate a risk report.
    Returns the job_id immediately without blocking the API.
    """
    task = generate_risk_report.delay(run_id=req.run_id, admin_email=req.admin_email)
    return {
        "message": "Report generation started.",
        "job_id": task.id,
        "status": "PROCESSING"
    }

@router.get("/{job_id}")
async def get_report_status(job_id: str):
    """
    Checks the status of a Celery background job.
    """
    task_result = AsyncResult(job_id, app=celery_app)
    
    if task_result.state == 'PENDING':
        return {"job_id": job_id, "status": "PENDING", "result": None}
    elif task_result.state == 'SUCCESS':
        return {"job_id": job_id, "status": "COMPLETED", "result": task_result.result}
    elif task_result.state == 'FAILURE':
        return {"job_id": job_id, "status": "FAILED", "error": str(task_result.info)}
    else:
        return {"job_id": job_id, "status": task_result.state, "result": None}
