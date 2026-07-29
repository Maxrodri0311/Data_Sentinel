from app.infrastructure.ml.risk_model import risk_model
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

def evaluate_transaction_risk(transaction_data: dict) -> dict:
    """
    Hybrid Risk Engine:
    1. Hard Rules (Deterministic)
    2. ML Isolation Forest (Behavioral)
    """
    amount = transaction_data.get("amount", 0)
    hour_of_day = transaction_data.get("hour_of_day", 12)
    velocity_1h = transaction_data.get("velocity_1h", 0)
    cross_border = transaction_data.get("cross_border", 0)
    
    # 1. HARD RULES
    if amount > settings.MAX_TRANSACTION_AMOUNT:
        return {
            "risk_score": 100.0,
            "is_anomaly": True,
            "narrative": f"ALTO RIESGO (100.0/100). Regla DURA activada: Monto excede límite máximo permitido ({settings.MAX_TRANSACTION_AMOUNT}).",
            "shap_top_feature": None
        }
    if velocity_1h > settings.MAX_TRANSACTION_VELOCITY:
        return {
            "risk_score": 90.0,
            "is_anomaly": True,
            "narrative": f"ALTO RIESGO (90.0/100). Regla DURA activada: Alta frecuencia de transacciones (>{settings.MAX_TRANSACTION_VELOCITY}).",
            "shap_top_feature": None
        }
        
    # 2. ML MODEL (Isolation Forest + SHAP)
    try:
        ml_result = risk_model.predict_risk(
            amount=amount, 
            hour_of_day=hour_of_day, 
            velocity_1h=velocity_1h, 
            cross_border=cross_border
        )
        return ml_result
    except Exception as e:
        logger.error(f"Error calling ML model: {e}")
        # Fallback in case ML fails
        return {
            "risk_score": 0.0,
            "is_anomaly": False,
            "narrative": f"Fallback: Error evaluando modelo ML. {str(e)}",
            "shap_top_feature": None
        }
