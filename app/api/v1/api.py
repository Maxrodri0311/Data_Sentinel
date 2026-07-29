from fastapi import APIRouter
from app.api.v1.endpoints import upload, reconcile, risk, reports

api_router = APIRouter()

# Include endpoint routers here
api_router.include_router(upload.router, prefix="/upload", tags=["Upload & Ingestion"])
api_router.include_router(reconcile.router, prefix="/reconcile", tags=["Reconciliation"])
api_router.include_router(risk.router, prefix="/risk", tags=["Risk & ML Engine"])
api_router.include_router(reports.router, prefix="/reports", tags=["Asynchronous Reports"])
