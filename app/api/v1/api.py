from fastapi import APIRouter, Depends
from app.api.v1.endpoints import upload, reconcile, risk, reports
from app.api.dependencies.auth import get_api_key

api_router = APIRouter()

# Include endpoint routers here
api_router.include_router(upload.router, prefix="/upload", tags=["Upload & Ingestion"], dependencies=[Depends(get_api_key)])
api_router.include_router(reconcile.router, prefix="/reconcile", tags=["Reconciliation"], dependencies=[Depends(get_api_key)])
api_router.include_router(risk.router, prefix="/risk", tags=["Risk & ML Engine"], dependencies=[Depends(get_api_key)])
api_router.include_router(reports.router, prefix="/reports", tags=["Asynchronous Reports"], dependencies=[Depends(get_api_key)])
