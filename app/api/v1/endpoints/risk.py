from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.application.use_cases.risk_analysis import evaluate_transaction_risk

router = APIRouter()

class RiskAnalysisRequest(BaseModel):
    amount: float = Field(..., ge=0, description="Transaction amount")
    hour_of_day: int = Field(..., ge=0, le=23, description="Hour of the day (0-23)")
    velocity_1h: int = Field(..., ge=0, description="Number of transactions in the last hour")
    cross_border: int = Field(0, ge=0, le=1, description="1 if international, 0 if domestic")

@router.post("/analyze")
async def analyze_risk(req: RiskAnalysisRequest):
    """
    Analyzes transaction risk using the Hybrid Engine (Hard Rules + Isolation Forest).
    """
    result = evaluate_transaction_risk(req.model_dump())
    return result
